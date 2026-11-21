#!/usr/bin/env python3
"""Recompute the figures of entry 0015 from the published run folders.

    python3 -I analyze.py ENTRY_0015_DIR ENTRIES_DIR

ENTRY_0015_DIR is the folder of entry 0015; ENTRIES_DIR is the `entries` folder (entries 0013 and 0014 supply
the reference runs). Prints figures only. Standard library only. Line numbers are lines of the published
server.log counted by splitting on the newline character only (the log holds carriage-return progress bars).
Where a figure is derived rather than copied, the line says so.
"""
import datetime
import difflib
import glob
import json
import os
import re
import statistics
import sys

ENTRY, ENTRIES = sys.argv[1], sys.argv[2]
RUNS = {
    "N1": "2026-11-21-vllm-n1-kv16-len12800-cgnone", "N2": "2026-11-21-vllm-n2-kv16-len49152-nomtp",
    "N3": "2026-11-21-vllm-n3-kv16-len12800-hwq1", "N4": "2026-11-21-vllm-n4-fp8-len12800-tritonattn",
    "N5": "2026-11-21-vllm-n5-fp8-len12800-rocm", "N6": "2026-11-21-vllm-n6-fp8-len48000-best",
}
E14 = glob.glob(os.path.join(ENTRIES, "0014-*"))[0]
E13 = glob.glob(os.path.join(ENTRIES, "0013-*"))[0]
OTHER = {  # runs of other entries used as comparison rows
    "P/r1": (E14, "2026-11-19-vllm-r1-kv16-len12800"), "P/r2": (E14, "2026-11-19-vllm-r2-fp8-len12800"),
    "P/r3": (E14, "2026-11-19-vllm-r3-fp8-len48000"), "P/r4": (E14, "2026-11-19-vllm-r4-fp8-len49152"),
    "P/r5": (E14, "2026-11-20-vllm-r5-fp8-len49152-nomtp"),
    "T12": (E13, "2026-11-19-vllm-tp1-len12800"), "T49": (E13, "2026-11-19-vllm-tp1-len49152-nomtp"),
}


def art(k, *p):
    if k in RUNS:
        return os.path.join(ENTRY, "runs", RUNS[k], "artifacts", *p)
    base, run = OTHER[k]
    return os.path.join(base, "runs", run, "artifacts", *p)


def lines(path):
    with open(path, "rb") as f:
        return f.read().decode("utf-8", "replace").split("\n")


def first(ls, pat):
    for n, l in enumerate(ls, 1):
        if re.search(pat, l):
            return n, l
    return None, ""


def rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def med(v):
    return statistics.median(v) if v else None


def f(x, n=2):
    return "n/a" if x is None else ("%." + str(n) + "f") % x


def utc(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc)


def stats_ticks(ls):
    out = []
    for n, l in enumerate(ls, 1):
        m = re.search(r"INFO (\d\d-\d\d \d\d:\d\d:\d\d) \[loggers.py:\d+\] Engine 000: Avg prompt throughput: ([\d.]+) tokens/s, "
                      r"Avg generation throughput: ([\d.]+) tokens/s, Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%", l)
        if m:
            out.append((n, m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4)), int(m.group(5)), float(m.group(6))))
    return out


def cell_rows(k, cell):
    p = art(k, "cells", cell, "bench.jsonl")
    return rows(p) if os.path.isfile(p) and os.path.getsize(p) else []


print("== image digests (every run of this night and every comparison run)")
dig = {}
for k in list(RUNS) + list(OTHER):
    t = open(art(k, "image_digest.txt")).read().split()
    dig[k] = t[2]
print(len(dig), "digest files,", len(set(dig.values())), "distinct digest:", sorted(set(dig.values()))[0])

print("\n== status words, reasons, run clock")
for k in RUNS:
    st = open(art(k, "status.txt")).read().split("\n")
    reason = [l for l in st if l.startswith("reason: ")][0][len("reason: "):]
    print(k, "|", st[0], "| reason length %d chars | last 40 chars: %r" % (len(reason), reason[-40:]), "|",
          open(art(k, "start.time")).read().split()[0], "|", open(art(k, "healthy.time")).read().strip(), "|",
          open(art(k, "cells_summary.txt")).read().replace("\n", " ; "))

print("\n== configuration proof lines (config_assert.txt)")
for k in RUNS:
    ca = {l.split("=", 1)[0]: l.split("=", 1)[1] for l in lines(art(k, "config_assert.txt")) if re.match(r"^[A-Z_0-9]+=", l)}
    print(k, "ASSERT=%s" % ca["ASSERT"], "| INTENT %s" % ca["INTENT"], "| engine cgmode %s kv %s maxlen %s" % (ca["ENGINE_CGMODE"], ca["ENGINE_KV_DTYPE"], ca["ENGINE_MAX_SEQ_LEN"]),
          "| backends %s (%s line) | capture lines %s skip line %s | container HWQ %s | max running %s" % (
              ca["ATTN_BACKENDS_SELECTED"], ca["ATTN_SELECTION_LINES"], ca["CAPTURE_PROGRESS_LINES"], ca["CAPTURE_SKIP_LINE"],
              ca["CONTAINER_GPU_MAX_HW_QUEUES"], ca["MAX_RUNNING_REQS"]))
    print("    BATCH4=%s" % ca["BATCH4"][:170])
    print("    draft backend evidence: %s | FP8 validator line: %s" % (ca["DRAFT_BACKEND_EVIDENCE"], ca["FP8_VALIDATOR_LINE"]))
    ce = open(art(k, "container_env.txt")).read()
    print("    container_env.txt GPU_MAX_HW_QUEUES entries:", re.findall(r"GPU_MAX_HW_QUEUES=\d+", ce))
    ke = [l for l in lines(art(k, "kernel_events.txt")) if l.strip() and not l.startswith("#")]
    kl = [l for l in lines(art(k, "kernel_log_since_launch.txt")) if l.strip() and not l.startswith("#")]
    print("    kernel_events.txt non-comment lines: %d ; kernel_log_since_launch.txt non-comment lines: %d" % (len(ke), len(kl)))

print("\n== sizing and memory lines (server.log line numbers)")
for k in list(RUNS) + ["P/r5", "T12", "T49"]:
    ls = lines(art(k, "server.log"))
    out = []
    for lab, pat in (("model load", r"Model loading took"), ("block", r"Setting attention block size"), ("KV avail", r"Available KV cache memory"),
                     ("KV size", r"GPU KV cache size"), ("startup", r"Application startup complete")):
        n, l = first(ls, pat)
        out.append("%s L%s %s" % (lab, n, re.sub(r"^.*?\] ", "", l)[:150] if lab != "startup" else ""))
    print(k, " | ".join(out))
    n, l = first(ls, r"Actual usage is")
    m = re.search(r"Actual usage is ([\d.]+) GiB for consumed memory \(weights \+ non-torch\), ([\d.]+) GiB for peak activation, and ([\d.]+) GiB for CUDAGraph", l)
    print("    L%s consumed %s / activation %s / graphs %s GiB" % ((n,) + (m.groups() if m else ("?", "?", "?"))))
    gl = [(i, re.sub(r"^.*?\] ", "", x)) for i, x in enumerate(ls, 1) if "Graph capturing finished" in x]
    print("    graph capture lines:", gl, "| capture-skip warning line:", first(ls, r"Skipping encoder and decoder CUDA graph capture")[0])
    print("    ROCM_ATTN selection line:", first(ls, r"Using \w+ backend|Overriding with ROCM_ATTN")[0], "|", re.sub(r"^.*?\] ", "", first(ls, r"Using \w+ backend|Overriding with ROCM_ATTN")[1])[:140])
    print("    fused-draft fallback line:", first(ls, r"Fused multi-step draft decode is not supported")[0])
    sp = re.findall(r"Accepted: (\d+) tokens, Drafted: (\d+) tokens", "\n".join(ls))
    acc, dr = sum(int(a) for a, d in sp), sum(int(d) for a, d in sp)
    print("    SpecDecoding lines %d: drafted %d accepted %d = %s%%" % (len(sp), dr, acc, f(100 * acc / dr, 1) if dr else "n/a"))
for k in RUNS:
    sm = open(art(k, "sampler.log")).read()
    v = [int(m.group(2)) for m in re.finditer(r'vram_mb_sysfs="(\d+) (\d+)"', sm)]
    h = len(re.findall(r"health=200", sm))
    print(k, "sampler.log: %d samples (%d with health=200), highest used-card reading %d MiB = %.2f GiB, other card max %d MiB" % (
        len(v), h, max(v), max(v) / 1024, max(int(m.group(1)) for m in re.finditer(r'vram_mb_sysfs="(\d+) (\d+)"', sm))))
    print("    after_kill.txt:", open(art(k, "after_kill.txt")).read().split("\n")[0], "| start.out card total:", re.search(r"vram_total_mb_sysfs=(.*)", open(art(k, "start.out")).read()).group(1))

print("\n== launch-line differences (token diff of docker_cmd.txt; the first name is the base)")
def toks(k):
    return open(art(k, "docker_cmd.txt")).read().split()
PAIRS = [("N1", "N5"), ("N5", "N6"), ("N1", "N3"), ("N1", "N2"), ("N1", "N4"), ("N5", "N4"), ("N2", "N3"), ("P/r1", "N3"), ("P/r1", "N1"), ("P/r2", "N5"),
         ("P/r2", "N4"), ("P/r3", "N6"), ("P/r5", "N2"), ("T12", "N1"), ("T12", "N4"), ("T49", "N2")]
for a, b in PAIRS:
    ta, tb = toks(a), toks(b)
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    d = [(" ".join(ta[i1:i2]) or "-", " ".join(tb[j1:j2]) or "-") for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal"]
    print("%s -> %s:" % (a, b), d)

print("\n== cells")
for k in RUNS:
    print("-- " + k)
    for cell in ("single12k_cold", "sample_t0", "single40k_cold"):
        rs = cell_rows(k, cell)
        if not rs:
            continue
        if cell == "sample_t0":
            r = rs[0]
            print("   sample_t0: prompt %d cached %s chars %d | first token %.2f s total %.2f s | out %d tok finish %s | prompt sha %s output sha %s output chars %d status %s" % (
                r["prompt_tokens"], r["cached_tokens"], r["prompt_chars"], r["ttft_s"], r["total_s"], r["completion_tokens"], r["finish_reason"],
                r["prompt_sha256"][:16], r["output_sha256"][:16], r["output_chars"], r["status"]))
            continue
        for r in sorted(rs, key=lambda r: r.get("seed", 0)):
            pt, ct = r["prompt_tokens_usage"], r.get("cached_tokens") or 0
            pre = (pt - ct) / r["ttft_s"]
            print("   %-15s seed %s: prompt %d cached %d first token %.2f s derived prefill %.1f t/s | out %d tok finish %s decode %.2f t/s | total %.2f s status %s" % (
                cell, r["seed"], pt, ct, r["ttft_s"], pre, r["completion_tokens"], r["finish_reason"], r["decode_tps"], r["total_s"], r["status"]))
        if cell == "single12k_cold":
            tt = [r["ttft_s"] for r in rs]; dd = [r["decode_tps"] for r in rs]; pp = [(r["prompt_tokens_usage"] - (r.get("cached_tokens") or 0)) / r["ttft_s"] for r in rs]
            print("   single12k_cold median first token %.2f (%.2f to %.2f) s; decode %.2f (%.2f to %.2f) t/s; derived prefill %.1f (%.1f to %.1f) t/s; completion tokens %d" % (
                med(tt), min(tt), max(tt), med(dd), min(dd), max(dd), med(pp), min(pp), max(pp), sum(r["completion_tokens"] for r in rs)))
            r0 = sorted(rs, key=lambda r: r["seed"])[0]
            cl = r0["chunk_log"]
            gaps = [b[0] - a[0] for a, b in zip(cl, cl[1:])]
            print("   seed 0 chunk log: %d chunks, median gap %.3f s, tokens per chunk %.2f" % (len(cl), med(gaps), r0["tokens_per_chunk"]))
        if cell == "single40k_cold":
            r = rs[0]
            cl = r["chunk_log"]
            gaps = [b[0] - a[0] for a, b in zip(cl, cl[1:])]
            print("   single40k_cold: %d chunks, median gap %.2f s, max_tokens %s, cap hit: %s" % (len(cl), med(gaps), r["max_tokens"], r["finish_reason"] == "length"))
            ls = lines(art(k, "server.log"))
            t0, t1 = utc(r["start"]), utc(r["end"])
            tk = [t for t in stats_ticks(ls) if t0.strftime("%m-%d %H:%M:%S") <= t[1] <= t1.strftime("%m-%d %H:%M:%S")]
            print("   server stats ticks inside the cell (%s to %s UTC): %d; Running values %s; KV usage values %s" % (
                t0.strftime("%H:%M:%S"), t1.strftime("%H:%M:%S"), len(tk), sorted({t[4] for t in tk}), sorted({t[6] for t in tk})))
            r1 = [t for t in tk if t[4] == 1]
            print("   ticks with Running 1: %d (log lines %d to %d), Waiting values %s, KV usage values %s" % (
                len(r1), r1[0][0], r1[-1][0], sorted({t[5] for t in r1}), sorted({t[6] for t in r1})))
    b = cell_rows(k, "batch4_cold")
    if b:
        b = sorted(b, key=lambda r: r["stream"])
        for r in b:
            print("   batch4_cold stream %d: prompt %d first token %.2f s out %d tok finish %s decode %.2f t/s" % (
                r["stream"], r["prompt_tokens_usage"], r["ttft_s"], r["completion_tokens"], r["finish_reason"], r["decode_tps"]))
        tot = sum(r["completion_tokens"] for r in b)
        wall = b[0]["run_wall_s"]
        print("   batch4_cold: %d tokens / call wall %.1f s = %.2f t/s (row run_agg_tps %.2f)" % (tot, wall, tot / wall, b[0]["run_agg_tps"]))
        iv = [(r["first_content_ts"], r["last_content_ts"]) for r in b]
        ev = sorted([(s, 1) for s, e in iv] + [(e, -1) for s, e in iv])
        cur = mx = 0
        for t, d in ev:
            cur += d; mx = max(mx, cur)
        lo, hi = max(s for s, e in iv), min(e for s, e in iv)
        print("   batch4_cold: most client streams between their own first and last chunk at the same moment: %d ; four-stream common window %.1f s" % (mx, max(0, hi - lo)))
        if hi > lo:
            per = []
            for r in b:
                n = sum(1 for t, c in r["chunk_log"] if lo <= t <= hi)
                per.append(n * r["tokens_per_chunk"] / (hi - lo))
            print("   derived per-stream rate inside the window (chunks in window x row tokens-per-chunk / window): %s ; sum %.1f t/s" % (
                " / ".join("%.2f" % p for p in per), sum(per)))
        ls = lines(art(k, "server.log"))
        t0 = utc(min(r["start"] for r in b)).strftime("%m-%d %H:%M:%S")
        t1 = utc(max(r["end"] for r in b)).strftime("%m-%d %H:%M:%S")
        tk = [t for t in stats_ticks(ls) if t0 <= t[1] <= t1]
        print("   server stats ticks during the batch cell: %d ; Running values %s ; Waiting values %s" % (len(tk), sorted({t[4] for t in tk}), sorted({t[5] for t in tk})))
        q = [t for t in tk if t[4] >= 4 and t[3] > 0 and t[2] == 0.0]
        print("   ticks with Running>=4, generation>0, prompt throughput 0.0 (simple test, not the harness proof): %d%s" % (
            len(q), (" (log lines %d to %d, %s to %s, generation %.1f to %.1f t/s, KV usage %s%%)" % (
                q[0][0], q[-1][0], q[0][1][-8:], q[-1][1][-8:], min(t[3] for t in q), max(t[3] for t in q), sorted({t[6] for t in q}))) if q else ""))
        r3 = [t for t in tk if t[4] == 3]
        if r3:
            print("   ticks with Running 3: %d (Waiting values %s, KV usage values %s, generation %.1f to %.1f t/s, prompt-throughput values max %.1f)" % (
                len(r3), sorted({t[5] for t in r3}), sorted({t[6] for t in r3}), min(t[3] for t in r3), max(t[3] for t in r3), max(t[2] for t in r3)))
            for t in r3:
                print("      L%d %s prompt %.1f gen %.1f Running %d Waiting %d KV %.1f%%" % t)
        r2 = [t for t in tk if t[4] == 2 and t[5] > 0]
        for t in r2:
            print("      Running 2 / Waiting>0: L%d %s prompt %.1f gen %.1f Running %d Waiting %d KV %.1f%%" % t)
print("\n== sample_t0 output files (sha256 of the published text file, with and without the final newline)")
import hashlib
for k in RUNS:
    b = open(art(k, "cells", "sample_t0", "sample_t0_output_seed0.txt"), "rb").read()
    print(k, hashlib.sha256(b).hexdigest()[:16], hashlib.sha256(b.rstrip(b"\n")).hexdigest()[:16], len(b), "bytes")

print("\n== comparison rows from other entries (single12k_cold, from their bench.jsonl)")
for k in ("P/r5", "T12", "T49"):
    rs = cell_rows(k, "single12k_cold")
    tt = [r["ttft_s"] for r in rs]; dd = [r["decode_tps"] for r in rs]
    pp = [(r["prompt_tokens_usage"] - (r.get("cached_tokens") or 0)) / r["ttft_s"] for r in rs]
    r0 = sorted(rs, key=lambda r: r["seed"])[0]
    cl = r0["chunk_log"]
    gaps = [b[0] - a[0] for a, b in zip(cl, cl[1:])]
    print(k, "first token median %.2f (%.2f to %.2f) s ; decode median %.2f (%.2f to %.2f) t/s ; derived prefill median %.1f t/s ; seed 0 median chunk gap %.3f s tokens/chunk %.2f" % (
        med(tt), min(tt), max(tt), med(dd), min(dd), max(dd), med(pp), med(gaps), r0["tokens_per_chunk"]))
for k in ("P/r1", "P/r2", "P/r3", "P/r4"):
    ls = lines(art(k, "server.log"))
    print(k, "engine line:", " ".join(re.search(r"%s=\w+" % x, "\n".join(ls)).group(0) for x in ("kv_cache_dtype", "max_seq_len")) + " " + re.search(r"cudagraph_mode': <CUDAGraphMode\.(\w+)", "\n".join(ls)).group(0),
          "| speculator capture line", first(ls, r"Capturing model for speculator")[0], "| too-many-resources line", first(ls, r"too many resources requested for launch")[0],
          "| KV sizing lines", sum(1 for l in ls if re.search(r"Available KV cache|GPU KV cache size", l)),
          "| GPU_MAX_HW_QUEUES in docker_cmd:", re.findall(r"GPU_MAX_HW_QUEUES=\d", open(art(k, "docker_cmd.txt")).read()))

print("\n== ratios used in the README (derived)")
def cellmed(k, key):
    rs = cell_rows(k, "single12k_cold")
    return med([r[key] for r in rs])
for a, b, key, lab in (("N1", "T12", "ttft_s", "first token N1 / T12"), ("N1", "T12", "decode_tps", "decode T12 / N1"),
                       ("N4", "N5", "decode_tps", "decode N4 / N5"), ("N4", "T12", "decode_tps", "decode T12 / N4"),
                       ("N3", "N1", "decode_tps", "decode N3 / N1"), ("N2", "T49", "decode_tps", "decode T49 / N2"),
                       ("N2", "P/r5", "decode_tps", "decode N2 / P/r5"), ("N6", "N5", "decode_tps", "decode N6 / N5"),
                       ("N5", "N1", "decode_tps", "decode N5 / N1"), ("N5", "N1", "ttft_s", "first token N5 / N1"),
                       ("N6", "P/r5", "decode_tps", "decode N6 / P/r5"), ("N6", "N2", "decode_tps", "decode N6 / N2"),
                       ("N6", "P/r5", "ttft_s", "first token N6 / P/r5"), ("N6", "N2", "ttft_s", "first token N6 / N2"),
                       ("N4", "N5", "ttft_s", "first token N4 / N5"), ("N4", "T12", "ttft_s", "first token N4 / T12"),
                       ("N2", "T49", "ttft_s", "first token N2 / T49"), ("N2", "P/r5", "ttft_s", "first token N2 / P/r5")):
    va, vb = cellmed(a, key), cellmed(b, key)
    print("%-26s %s = %.3f, %s = %.3f, ratio second/first %.3f, first/second %.3f" % (lab, a, va, b, vb, vb / va, va / vb))
print("KV tokens at 16-bit 12800 N1 44,800 vs fp8 N5 62,720: %.3f ; N5 62,720 vs N6 112,000 at the same 5.12 GiB" % (62720 / 44800))
print("KV pool N3 16,914 vs N1 44,800: %.3f ; N3 1.92 GiB vs N1 5.13 GiB: shortfall %.2f GiB" % (16914 / 44800, 5.13 - 1.92))
print("N3 memory split minus N1: consumed %.2f, activation %.2f, graphs %.2f GiB; model loading 20.98 - 19.05 = %.2f GiB" % (21.59 - 19.91, 4.07 - 2.54, 0.47 - 0.0, 20.98 - 19.05))
print("40k per-step ratio %.2f (3.40 / 1.11 s) for context ratio %.2f (37,443 / 11,406 tokens)" % (3.40 / 1.11, 37443 / 11406))

print("\n== thermal readings (cells/*/thermal.log: one sample per '=== ' header; amd-smi THROTTLE_STATUS of GPU 1 = the used card)")
for k in RUNS:
    for cell in ("single12k_cold", "sample_t0", "batch4_cold", "single40k_cold"):
        p = art(k, "cells", cell, "thermal.log")
        if not os.path.isfile(p):
            continue
        txt = "\n".join(lines(p))
        blocks = [b for b in re.split(r"^=== ", txt, flags=re.M) if b.strip()]
        thr = 0
        jmax = pmax = 0.0
        for b in blocks:
            m = re.search(r"GPU: 1 +SOCKET_POWER: (\d+) W +THROTTLE_STATUS: (\w+)", b)
            if m and m.group(2) == "THROTTLED":
                thr += 1
            for m2 in re.finditer(r"pub 0000:02:00\.0 j=([\d.]+) mem=[\d.]+ edge=[\d.]+ power_w=([\d.]+)", b):
                jmax = max(jmax, float(m2.group(1))); pmax = max(pmax, float(m2.group(2)))
        print("%s %-15s samples %3d, GPU 1 THROTTLED in %2d, junction max %.0f C, socket power max %.0f W" % (k, cell, len(blocks), thr, jmax, pmax))
