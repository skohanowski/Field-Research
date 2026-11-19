#!/usr/bin/env python3
"""summarize.py -- figures per run for the contention tests, read-only over the raw bench_conc.py rows. FIGURES ONLY: no verdict on the batch-size hypothesis, no ranking, no comparison text.

usage: python3 -I summarize.py [--root DIR] [--labels L1,L2,...]
Default root = the folder this script is in; default labels = the eight runs of the 2026-11-19 night (runs that do not exist are listed as "no run folder"); the 18 Nov labels can be passed with --labels.
2026-11-19 additions: (1) interference rows also print the LONGEST GAP between two content chunks of the decoding neighbour inside the overlap window (computed from the row's chunk_log, same function as chain_client.py);
  (2) the agentic_chains cell (P1): per kind of turn (cold_first = turn 1, cached_delta = cached prefix plus delta, cache_miss_compaction, and the large-tool-result turns) the first token, prefill tokens, cached tokens and, over the neighbours that were decoding while that turn prefilled, their decode rate and longest gap.
Per run: status.txt, batch / vllm_config, kernel event count, VRAM and GTT peaks (the memory record lines of run_notes.md), then per cell (rows with status 'ok' unless noted; every row's status is shown where it is not ok):
  single12k_cold   seeds 0-2: first token (ttft_s), decode (decode_tps, per stream, tokens/s after the first token), prefill rate (server timings.prompt_per_second, llama.cpp only)
  single12k_warm   seeds 1-3 (seed 0 is the cache primer, excluded by seed number): same
  single12k_exact_repeat / x4_cold  (vLLM runs only): same fields, x4 per stream
  x4_warm          seeds 1-3: aggregate t/s of the call (run_agg_tps), per-stream first token and decode of the call
  interference_2x40k  per seed: stream 0 = the stream already decoding: decode rate while the neighbour's prompt prefilled (overlap_decode_tps, overlap_tokens, window_s, neighbour_prefill_s, coverage) and its whole-reply decode;
                      stream 1 = the long prompt prefilled beside it: first token, prefill rate (timings.prompt_per_second), prompt tokens, decode afterwards. Rows marked window_partial are shown WITH their measured values and their status.
"""
import importlib.util, json, math, os, statistics, sys
sys.dont_write_bytecode = True      # the chain_client.py module is loaded by path below; no .pyc may be written into the run folder

def _load_chain_client():
    # the gap function lives in chain_client.py (one definition); this script is run with -I, so the file is loaded by path
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chain_client.py")
    spec = importlib.util.spec_from_file_location("chain_client", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
CC = _load_chain_client()

ORDER = ["ch-b2048", "ch-b512", "vllm-tp2-mnbt8192", "vllm-tp2-mnbt2048", "vllm-tp1-len12800", "vllm-tp1-len49152-mnbt2048", "vllm-tp1-len49152-nomtp", "kvf16-b2048"]
CELLS = ["single12k_cold", "single12k_warm", "single12k_exact_repeat", "x4_cold", "x4_warm", "interference_2x40k", "agentic_chains"]


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def f(v, d=2):
    return "n/a" if not num(v) else ("%.*f" % (d, v))


def med(vs):
    vs = [v for v in vs if num(v)]
    return statistics.median(vs) if vs else None


def rng(vs):
    vs = [v for v in vs if num(v)]
    return "n/a" if not vs else "%s (%s to %s, n=%d)" % (f(statistics.median(vs)), f(min(vs)), f(max(vs)), len(vs))


def rows(path):
    out = []
    if not os.path.isfile(path):
        return out
    for l in open(path, errors="replace"):
        l = l.strip()
        if l:
            try:
                out.append(json.loads(l))
            except Exception:
                out.append({"status": "unparseable line"})
    return out


def row_gap(r):
    """longest gap between two content chunks of this (neighbour) row inside its overlap window; None when the row has no window or no chunk log."""
    w0, w1, lg = r.get("overlap_window_start"), r.get("overlap_window_end"), r.get("chunk_log")
    if not num(w0) or not num(w1) or w1 <= w0 or not lg:
        return None
    return CC.longest_gap(lg, w0, w1)


def chain_groups(rs):
    g = {"cold_first (turn 1, cold)": [r for r in rs if r.get("kind") == "cold_first"],
         "cached_delta (cached prefix + delta)": [r for r in rs if r.get("kind") == "cached_delta" and not r.get("large_result")],
         "cached_delta with the LARGE tool result": [r for r in rs if r.get("kind") == "cached_delta" and r.get("large_result")],
         "cache_miss_compaction (prefix rewritten)": [r for r in rs if r.get("kind") == "cache_miss_compaction"]}
    return g


def pps(r):
    return (r.get("timings") or {}).get("prompt_per_second")


def readtxt(p):
    try:
        return open(p, errors="replace").read()
    except Exception:
        return None


def run_summary(root, label):
    d = os.path.join(root, label); print("=" * 100); print("RUN %s" % label)
    if not os.path.isdir(d):
        print("  no run folder"); return
    st = readtxt(os.path.join(d, "status.txt")); print("  status.txt: %s" % ("absent (absent means failed)" if st is None else " | ".join(x for x in st.strip().splitlines()[:2])))
    for fn in ("batch.txt", "vllm_config.txt"):
        t = readtxt(os.path.join(d, fn))
        if t: print("  %s: %s" % (fn, t.strip()))
    ke = readtxt(os.path.join(d, "kernel_events.txt"))
    print("  kernel GPU events: %s" % ("not captured" if ke is None else "%d line(s)" % sum(1 for l in ke.splitlines() if l and not l.startswith("#"))))
    notes = readtxt(os.path.join(d, "run_notes.md")) or ""
    for l in notes.splitlines():
        if l.startswith("- VRAM used") or l.startswith("- GTT used") or l.startswith("memory record:"): print("  " + l.lstrip("- "))
    for cell in CELLS:
        rs = rows(os.path.join(d, "cells", cell, "bench.jsonl"))
        if not rs:
            continue
        print("  -- %s: %d row(s)" % (cell, len(rs)))
        bad = [r for r in rs if r.get("status") != "ok"]
        if cell in ("single12k_cold", "single12k_warm", "single12k_exact_repeat"):
            sel = [r for r in rs if r.get("status") == "ok" and (cell != "single12k_warm" or r.get("seed") != 0)]
            print("     first token s  %s" % rng([r.get("ttft_s") for r in sel]))
            print("     decode t/s     %s" % rng([r.get("decode_tps") for r in sel]))
            print("     prefill t/s    %s" % rng([pps(r) for r in sel]))
        elif cell in ("x4_cold", "x4_warm"):
            seeds = sorted({r.get("seed") for r in rs if cell != "x4_warm" or r.get("seed") != 0})
            for s in seeds:
                sel = sorted([r for r in rs if r.get("seed") == s and r.get("status") == "ok"], key=lambda r: r.get("stream", 0))
                print("     seed %s: aggregate %s t/s | first token per stream %s | decode per stream %s | call wall %s s" % (s, f(med([r.get("run_agg_tps") for r in sel])), [f(r.get("ttft_s"), 1) for r in sel], [f(r.get("decode_tps"), 1) for r in sel], f(med([r.get("run_wall_s") for r in sel]), 1)))
            allok = [r for r in rs if r.get("status") == "ok" and (cell != "x4_warm" or r.get("seed") != 0)]
            print("     pooled first token s %s ; pooled per-call aggregate %s" % (rng([r.get("ttft_s") for r in allok]), rng([r.get("run_agg_tps") for r in allok if r.get("stream") == 0])))
        elif cell == "agentic_chains":
            for seed in sorted({r.get("seed") for r in rs}):
                srs = [r for r in rs if r.get("seed") == seed]
                print("     seed %s: %d row(s), %d ok; plan %s" % (seed, len(srs), sum(1 for r in srs if r.get("status") == "ok"), (srs[0].get("plan_hash") if srs else "n/a")))
                for name, grp in chain_groups(srs).items():
                    ok = [r for r in grp if r.get("status") == "ok"]
                    if not grp:
                        continue
                    ent = [e for r in ok for e in (r.get("nb") or [])]
                    print("       %-42s n=%d ok=%d | first token s %s | prefill tokens %s | cached tokens %s | cached fraction %s" % (
                        name, len(grp), len(ok), rng([r.get("ttft_s") for r in ok]), rng([r.get("prompt_n") for r in ok]), rng([r.get("cache_n") for r in ok]), rng([r.get("cache_frac") for r in ok])))
                    print("       %-42s   neighbours decoding during the prefill: %d entries over %d rows | their decode t/s %s | their longest gap s %s (max %s)" % (
                        "", len(ent), sum(1 for r in ok if r.get("nb")), rng([e.get("tps") for e in ent]), rng([e.get("longest_gap_s") for e in ent]), f(max([e.get("longest_gap_s") for e in ent if num(e.get("longest_gap_s"))] or [None]), 1)))
        elif cell == "interference_2x40k":
            for s in sorted({r.get("seed") for r in rs}):
                for r in sorted([r for r in rs if r.get("seed") == s], key=lambda r: r.get("stream", 0)):
                    if r.get("stream") == 0:
                        print("     seed %s stream 0 (already decoding) [%s]: neighbour-prefill window decode %s t/s (%s tokens in %s s of a %s s prefill, coverage %s), longest gap between its chunks in the window %s s | own first token %s s, own prefill %s t/s | whole reply decode %s t/s, %s tokens" % (
                            s, r.get("status"), f(r.get("overlap_decode_tps")), f(r.get("overlap_tokens"), 1), f(r.get("window_s"), 1), f(r.get("neighbour_prefill_s"), 1), f(r.get("coverage")), f(row_gap(r), 2), f(r.get("ttft_s"), 1), f(pps(r), 0), f(r.get("decode_tps")), r.get("completion_tokens")))
                    else:
                        print("     seed %s stream 1 (long prompt beside it) [%s]: first token %s s | prefill %s t/s, %s prompt tokens | decode afterwards %s t/s" % (
                            s, r.get("status"), f(r.get("ttft_s"), 1), f(pps(r), 0), (r.get("timings") or {}).get("prompt_n", r.get("prompt_n")), f(r.get("decode_tps"))))
        if bad:
            print("     rows not ok: %s" % "; ".join("seed %s stream %s %s %s" % (r.get("seed"), r.get("stream"), r.get("status"), str(r.get("error", ""))[:120]) for r in bad))


def main():
    a = sys.argv[1:]; root = os.path.dirname(os.path.abspath(__file__)); labels = ORDER
    while a:
        k = a.pop(0)
        if k == "--root": root = a.pop(0)
        elif k == "--labels": labels = a.pop(0).split(",")
        else: print("usage: summarize.py [--root DIR] [--labels L1,L2]"); return 2
    print("Contention tests (2026-11-19): figures per run (read-only over the raw rows; NO verdict is drawn here)"); print("root: %s" % root)
    for l in labels: run_summary(root, l)
    return 0


sys.exit(main())
