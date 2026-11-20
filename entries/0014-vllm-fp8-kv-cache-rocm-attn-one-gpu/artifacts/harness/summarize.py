#!/usr/bin/env python3
"""summarize.py -- figures per run for the fp8 KV-cache tests, read-only over the raw rows. FIGURES ONLY: no verdict, no ranking.
vllm-fp8-20261119 DELTA against contention-20261119/summarize.py: (1) the five fp8-matrix labels; (2) per run: the configuration proof (config_assert.txt: attention backend and KV dtype as PROVEN from the server log), the fit-failure record, the KV capacity / block size lines, MTP acceptance summed from the SpecDecoding lines;
  (3) single12k rows: a DERIVED prefill rate (prompt tokens minus cached tokens, divided by the first-token time; vLLM sends no prompt_per_second) shown only where the server gives none; (4) the cell sample_t0 and, at the end, a table of the temperature-0 output samples
  with their exact-match flags against R1 and the configuration differences, so no comparison is presented as like-for-like when it is not. Everything else (including the interference printing) is the reference's.
Reference header follows.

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

ORDER = ["vllm-r1-kv16-len12800", "vllm-r2-fp8-len12800", "vllm-r3-fp8-len48000", "vllm-r4-fp8-len49152", "vllm-r5-fp8-len49152-nomtp"]
CELLS = ["single12k_cold", "single12k_warm", "single12k_exact_repeat", "x4_cold", "x4_warm", "interference_2x40k", "agentic_chains", "sample_t0"]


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


def derived_pps(r):
    """vLLM sends no timings.prompt_per_second: (usage.prompt_tokens - cached_tokens) / ttft_s. Includes queueing and the step that produces the first token, so it is a lower bound of the prefill rate."""
    u = r.get("usage") or {}
    p = u.get("prompt_tokens", r.get("prompt_tokens_usage")); c = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or r.get("cached_tokens") or 0; t = r.get("ttft_s")
    return (p - c) / t if num(p) and num(c) and num(t) and t > 0 else None


def kv_pairs(txt):
    out = {}
    for l in (txt or "").splitlines():
        if "=" in l and not l.startswith(("EVIDENCE", "KV_BLOCK_LINE")):
            k, v = l.split("=", 1); out.setdefault(k, v)
    return out


INTERF_LABELS = ("vllm-r3-fp8-len48000", "vllm-r4-fp8-len49152", "vllm-r5-fp8-len49152-nomtp")


def mtp_acceptance(d, mtp0, interf=False):
    if mtp0: return "MTP absent by design (speculative_config=None expected; see status.txt)"
    log = readtxt(os.path.join(d, "server.log"))
    if log is None: return "n/a (no server.log)"
    import re
    dr = ac = n = 0
    for l in log.splitlines():
        if "SpecDecoding metrics" in l:
            a = re.search(r"Accepted: (\d+) tokens", l); b = re.search(r"Drafted: (\d+) tokens", l)
            if a and b: ac += int(a.group(1)); dr += int(b.group(1)); n += 1
    return "accepted %d / drafted %d = %s (sum of %d SpecDecoding lines in the server log; %s)" % (ac, dr, ("%.1f%%" % (100.0 * ac / dr)) if dr else "n/a", n, ("includes the warm-up, the sample request AND the interference_2x40k cell (2 seeds x 2 streams, ~40k context): a different request mix, NOT comparable with the R1/R2 figure" if interf else "includes the warm-up and the sample request"))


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
    ca = readtxt(os.path.join(d, "config_assert.txt")); cfg = kv_pairs(ca)
    if ca is None: print("  configuration proof: config_assert.txt ABSENT (not proven)")
    elif "ASSERT" not in cfg: print("  configuration proof: %s" % ca.strip()[:200])
    else:
        print("  configuration proof: %s | intent %s | engine kv_cache_dtype=%s max_seq_len=%s | attention backend(s) selected in the log: %s (%s line(s)), env pin line: %s | %s" % (
            cfg.get("ASSERT"), cfg.get("INTENT"), cfg.get("ENGINE_KV_DTYPE"), cfg.get("ENGINE_MAX_SEQ_LEN"), cfg.get("ATTN_BACKENDS_SELECTED"), cfg.get("ATTN_SELECTION_LINES"), cfg.get("PIN_LINE"), cfg.get("ASSERT_REASON", "")[:300]))
    ml = readtxt(os.path.join(d, "memory_lines.txt")) or ""
    for l in ml.splitlines():
        if any(k in l for k in ("Available KV cache memory", "GPU KV cache size", "Setting attention block size", "estimated maximum model length")): print("  server log: " + l.split("] ", 1)[-1][:260])
    fit = readtxt(os.path.join(d, "FIT_FAILURE"))
    if fit: print("  FIT FAILURE (a recorded result, not a harness failure; configuration %s): %s" % ("PROVEN" if cfg.get("ASSERT") == "PASS" else "NOT PROVEN", fit.strip()[:300]))
    vc = readtxt(os.path.join(d, "vllm_config.txt")) or ""
    print("  MTP acceptance: %s" % mtp_acceptance(d, "mtp=0" in vc, label in INTERF_LABELS or os.path.isdir(os.path.join(d, "cells", "interference_2x40k"))))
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
            if not any(num(pps(r)) for r in sel):
                print("     prefill t/s (DERIVED: (prompt tokens - cached tokens) / first-token time, lower bound; the server reports none)  %s" % rng([derived_pps(r) for r in sel]))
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
        elif cell == "sample_t0":
            for r in rs:
                of = os.path.join(d, "cells", cell, r.get("output_file") or "none")
                tx = readtxt(of)
                print("     seed %s [%s]: %s completion tokens, finish %s, first token %s s, total %s s | prompt sha256 %s | output sha256 %s | output file %s%s" % (
                    r.get("seed"), r.get("status"), r.get("completion_tokens"), r.get("finish_reason"), f(r.get("ttft_s")), f(r.get("total_s"), 1), str(r.get("prompt_sha256"))[:16], str(r.get("output_sha256"))[:16], r.get("output_file"), "" if tx is not None else " (MISSING)"))
                if tx: print("     output starts: %r" % tx[:140])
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


def sample_table(root, labels):
    """temperature-0 samples side by side; exact-match flags and the common-prefix length against the first run that has a sample (R1 when it ran); only runs with ASSERT=PASS and a status other than failed are tabled, kv comes from the engine value in config_assert.txt; the configuration differences are printed so nothing reads as like-for-like when it is not."""
    items = []; unproven = []
    for l in labels:
        d = os.path.join(root, l); rs = [r for r in rows(os.path.join(d, "cells", "sample_t0", "bench.jsonl")) if r.get("status") == "ok"]
        if not rs: continue
        r = rs[0]; vc = kv_pairs((readtxt(os.path.join(d, "vllm_config.txt")) or "").replace(" ", "\n").replace("(", "\n(")); tx = readtxt(os.path.join(d, "cells", "sample_t0", r.get("output_file") or "none"))
        cfg = kv_pairs(readtxt(os.path.join(d, "config_assert.txt"))); st = (readtxt(os.path.join(d, "status.txt")) or "status: absent").splitlines()[0].replace("status:", "").strip()
        if "ENGINE_KV_DTYPE" in cfg: vc["kv_cache_dtype"] = cfg["ENGINE_KV_DTYPE"]      # what the log proved, not what the launch line asked for
        if cfg.get("ASSERT") != "PASS" or st == "failed" or st == "absent":
            unproven.append((l, st, cfg.get("ASSERT", "ABSENT"))); continue
        items.append((l, r, vc, tx))
    print("=" * 100); print("TEMPERATURE-0 OUTPUT SAMPLES (figures only; fixed prompt, greedy; NO verdict). Exact match and common prefix are against %s." % (items[0][0] if items else "n/a"))
    for l, st, pr in unproven: print("  %-30s NOT COMPARABLE: status %s, configuration proof %s (the log did not prove the intended backend and KV dtype, or the run failed); left out of the table and never used as the baseline" % (l, st, pr))
    if not items: print("  no run with a PASS configuration proof has an ok sample row"); return
    b = items[0]
    for l, r, vc, tx in items:
        diffs = [k for k in ("kv_cache_dtype", "maxlen", "mtp") if vc.get(k) != b[2].get(k)]
        same_prompt = r.get("prompt_sha256") == b[1].get("prompt_sha256")
        cp = None
        if tx is not None and b[3] is not None:
            cp = next((i for i, (x, y) in enumerate(zip(tx, b[3])) if x != y), min(len(tx), len(b[3])))
        print("  %-30s kv=%-5s maxlen=%-6s mtp=%s | prompt sha %s%s | %s tokens | output sha %s | identical to %s: %s | common prefix %s of %s/%s chars | differs from %s in: %s" % (
            l, vc.get("kv_cache_dtype"), vc.get("maxlen"), vc.get("mtp"), str(r.get("prompt_sha256"))[:12], "" if same_prompt else " (PROMPT DIFFERS: not comparable)", r.get("completion_tokens"), str(r.get("output_sha256"))[:16], b[0],
            "yes" if r.get("output_sha256") == b[1].get("output_sha256") else "no", cp if cp is not None else "n/a", len(tx) if tx is not None else "?", len(b[3]) if b[3] is not None else "?", b[0], ", ".join(diffs) if diffs else "nothing (same kv dtype, max-model-len, MTP)"))
    print("  Notes: R2 against R1 changes the KV dtype only (both on ROCM_ATTN, same length, same MTP); a run that also differs in max-model-len or MTP is NOT a pure KV-dtype comparison. The RDNA_ATTN reference run (contention-20261119/vllm-tp1-len12800) saved no output text, so no sample from it exists.")


def main():
    a = sys.argv[1:]; root = os.path.dirname(os.path.abspath(__file__)); labels = ORDER
    while a:
        k = a.pop(0)
        if k == "--root": root = a.pop(0)
        elif k == "--labels": labels = a.pop(0).split(",")
        else: print("usage: summarize.py [--root DIR] [--labels L1,L2]"); return 2
    print("fp8 KV-cache tests (2026-11-19): figures per run (read-only over the raw rows; NO verdict is drawn here)"); print("root: %s" % root)
    print("Like-for-like rule: R2 vs R1 = KV dtype only (both ROCM_ATTN, Triton path, same length, MTP); R3/R4 vs R2 = max-model-len for the single-stream figures only (MTP acceptance is NOT like-for-like there: R3 to R5 add the interference cell to the log); R5 vs R4 = MTP. Against the RDNA_ATTN 16-bit reference run (contention-20261119/vllm-tp1-len12800) R1 changes the attention backend and R2..R5 change backend AND KV dtype: two variables at once.")
    for l in labels: run_summary(root, l)
    sample_table(root, labels)
    return 0


sys.exit(main())
