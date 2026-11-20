#!/usr/bin/env python3
"""Recompute the figures of entry 0014 from the published run folders.

    python3 -I analyze.py ENTRY_DIR REF_ENTRY_DIR

ENTRY_DIR is the folder of entry 0014; REF_ENTRY_DIR is the folder of entry 0013 (its three one-GPU vLLM
runs are the 16-bit RDNA_ATTN reference). Prints figures only. Standard library only.
"""
import json, os, re, sys

ENTRY, REF = sys.argv[1], sys.argv[2]
R = {
    "R1": "2026-11-19-vllm-r1-kv16-len12800", "R2": "2026-11-19-vllm-r2-fp8-len12800",
    "R3": "2026-11-19-vllm-r3-fp8-len48000", "R4": "2026-11-19-vllm-r4-fp8-len49152",
    "R5": "2026-11-20-vllm-r5-fp8-len49152-nomtp",
}


def art(run, *p):
    return os.path.join(ENTRY, "runs", R[run], "artifacts", *p)


def lines(path):
    with open(path, encoding="utf-8", errors="replace", newline="\n") as f:
        return f.read().split("\n")


def first(ls, pat):
    for n, l in enumerate(ls, 1):
        if re.search(pat, l):
            return n, l
    return None, None


def rows(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


print("== boot failures (R1 to R4): line numbers are server.log lines")
for k in ("R1", "R2", "R3", "R4"):
    ls = lines(art(k, "server.log"))
    cap, _ = first(ls, r"Capturing model for speculator")
    hsa, hl = first(ls, r"HSA_STATUS_ERROR_OUT_OF_RESOURCES")
    free = re.search(r"Available Free mem : (\d+) MB", hl or "")
    kern = re.search(r"kernel: (\w+)\]", hl or "")
    seg, _ = first(ls, r"private_seg_size")
    pseg = re.search(r"private_seg_size=(\d+), group_seg_size=(\d+)", "\n".join(ls))
    fail, _ = first(ls, r"EngineCore failed to start")
    tm, _ = first(ls, r"too many resources requested for launch")
    kv = sum(1 for l in ls if re.search(r"Available KV cache|GPU KV cache size|DOES NOT FIT|estimated maximum", l))
    cfg = re.search(r"kv_cache_dtype=(\w+)", "\n".join(ls))
    mlen = re.search(r"max_seq_len=(\d+)", "\n".join(ls))
    ml, mll = first(ls, r"Model loading took")
    bs = re.search(r"attention block size to (\d+)", "\n".join(ls))
    print(k, "engine kv=%s maxlen=%s" % (cfg.group(1), mlen.group(1)), "| model loading line", ml, re.search(r"took ([\d.]+) GiB", mll).group(1), "GiB",
          "| block", bs.group(1), "| speculator capture line", cap, "| HSA line", hsa,
          "free_mem_as_printed=%s MB" % free.group(1), "kernel=%s" % kern.group(1), "private_seg=%s group_seg=%s" % pseg.groups(),
          "| EngineCore failed line", fail, "| first 'too many resources' line", tm, "| KV sizing/fit lines", kv)

print("\n== R5 sizing lines")
ls = lines(art("R5", "server.log"))
for pat in (r"Model loading took", r"Setting attention block size", r"Available KV cache memory", r"GPU KV cache size",
            r"CUDA graph pool memory", r"Free memory on device", r"kv cache group sizes"):
    n, l = first(ls, pat)
    print(n, re.sub(r"^.*?\] ", "", l)[:400])

print("\n== KV bytes per token (rounded logged GiB, so about +/- 0.1 percent)")
fp8 = 4.65 * 1024 * 1024 / 125466
ref_log = lines(os.path.join(REF, "runs", "2026-11-19-vllm-tp1-len49152-nomtp", "artifacts", "server.log"))
n1, l1 = first(ref_log, r"Available KV cache memory")
n2, l2 = first(ref_log, r"GPU KV cache size")
print("reference lines", n1, n2, re.sub(r"^.*?\] ", "", l1), "|", re.sub(r"^.*?\] ", "", l2))
b16 = 4.8 * 1024 * 1024 / 71234
print("fp8 %.2f KiB/token, 16-bit %.2f KiB/token, ratio %.3f, tokens ratio %.3f" % (fp8, b16, fp8 / b16, 125466 / 71234))
print("pre-run figures of 34 and 68 KiB per token, the measured figures are %.1f and %.1f percent above them" % ((fp8 / 34 - 1) * 100, (b16 / 68 - 1) * 100))
print("fp8 KV for one 49152-token request at %.2f KiB/token: %.2f GiB (ignores block rounding)" % (fp8, 49152 * fp8 / 1024 / 1024))

print("\n== memory (sampler.log, sysfs MiB per card in PCI order; GiB = MiB / 1024; card total 30704 MiB)")
for k in R:
    v = re.findall(r'vram_mb_sysfs="(\d+) (\d+)"', open(art(k, "sampler.log")).read())
    hl = [int(b) for a, b in v]
    print(k, "samples", len(v), "peak GPU1 MiB", max(hl), "= %.2f GiB" % (max(hl) / 1024), "(%.1f percent of 30704 MiB, %d MiB spare)" % (max(hl) / 30704 * 100, 30704 - max(hl)),
          "| max on GPU0 MiB", max(int(a) for a, b in v))
    hs = re.findall(r"health=(\d+)", open(art(k, "sampler.log")).read())
    print("   samples with health=200:", sum(1 for h in hs if h == "200"))

print("\n== single12k_cold (one row per seed)")
for name, p in (("R5", art("R5", "cells", "single12k_cold", "bench.jsonl")),
                ("ref no-MTP 49152 16-bit RDNA_ATTN (0013)", os.path.join(REF, "runs", "2026-11-19-vllm-tp1-len49152-nomtp", "artifacts", "cells", "single12k_cold", "bench.jsonl")),
                ("ref MTP 12800 16-bit RDNA_ATTN (0013)", os.path.join(REF, "runs", "2026-11-19-vllm-tp1-len12800", "artifacts", "cells", "single12k_cold", "bench.jsonl"))):
    print(name)
    for r in rows(p):
        u = r["usage"]; c = u["prompt_tokens_details"]["cached_tokens"]
        print("  seed %s prompt %d cached %d ttft %.3f s derived prefill %.1f tok/s decode %.3f t/s completion %d finish %s" % (
            r["seed"], u["prompt_tokens"], c, r["ttft_s"], (u["prompt_tokens"] - c) / r["ttft_s"], r["decode_tps"], u["completion_tokens"], r["finish_reason"]))
a = rows(art("R5", "cells", "single12k_cold", "bench.jsonl")); b = rows(os.path.join(REF, "runs", "2026-11-19-vllm-tp1-len49152-nomtp", "artifacts", "cells", "single12k_cold", "bench.jsonl"))
med = lambda x: sorted(x)[len(x) // 2]
print("median first token R5 %.2f s, reference %.2f s, ratio %.2f; median decode %.3f vs %.3f t/s, ratio %.2f" % (
    med([r["ttft_s"] for r in a]), med([r["ttft_s"] for r in b]), med([r["ttft_s"] for r in a]) / med([r["ttft_s"] for r in b]),
    med([r["decode_tps"] for r in a]), med([r["decode_tps"] for r in b]), med([r["decode_tps"] for r in b]) / med([r["decode_tps"] for r in a])))

print("\n== sample_t0 row")
for r in rows(art("R5", "cells", "sample_t0", "bench.jsonl")):
    print({k: r[k] for k in ("seed", "temperature", "max_tokens", "prompt_tokens", "prompt_chars", "prompt_sha256", "completion_tokens", "finish_reason", "output_chars", "output_sha256", "ttft_s", "total_s", "status")})

print("\n== interference_2x40k, from the server.log stats lines (10 s windows)")
st = []
for l in lines(art("R5", "server.log")):
    m = re.search(r"11-20 (\d\d:\d\d:\d\d) \[loggers.py:\d+\] Engine 000: Avg prompt throughput: ([\d.]+) tokens/s, Avg generation throughput: ([\d.]+) tokens/s, Running: (\d+) reqs, Waiting: (\d+) reqs, GPU KV cache usage: ([\d.]+)%", l)
    if m:
        st.append((m.group(1), float(m.group(2)), float(m.group(3)), int(m.group(4)), int(m.group(5)), float(m.group(6))))
print("stats lines in the whole log:", len(st), "| lines with Waiting above 0:", sum(1 for s in st if s[4] > 0))
w = [s for s in st if s[0] >= "00:13:54"]
print("lines from 00:13:54 (after the previous cell) to the end:", len(w), "| first", w[0][0], "last", w[-1][0])
print("max KV cache usage in the cell: %.1f percent; Running values: %s" % (max(s[5] for s in w), sorted(set(s[3] for s in w))))
pr = [s for s in w if s[1] > 0]
for s in pr:
    print("prompt-throughput line", s[0], "= %.0f prompt tokens in 10 s (rate x 10)" % (s[1] * 10), "| generation %.1f t/s, Running %d, KV %.1f percent" % (s[2], s[3], s[5]))
gap = [s for s in w if "00:13:54" < s[0] < "00:18:34"]
print("stats lines stamped between 00:13:54 and 00:18:34 (exclusive):", len(gap))
a1 = [s for s in w if "00:18:34" <= s[0] <= "00:23:34"]
a2 = [s for s in w if s[0] > "00:23:34"]
print("generation tokens (rate x 10 s) 00:18:34 to 00:23:34: %.0f in %d lines" % (sum(s[2] * 10 for s in a1), len(a1)))
print("after 00:23:34: %.0f tokens in %d lines, rate range %.1f to %.1f t/s" % (sum(s[2] * 10 for s in a2), len(a2), min(s[2] for s in a2), max(s[2] for s in a2)))
print("from 00:18:34 on: %.0f tokens of 3000 possible (2 streams x 1500); rates are rounded to 0.1 t/s" % sum(s[2] * 10 for s in w if s[0] >= "00:18:34"))
t0 = 13 * 60 + 42
f1 = 18 * 60 + 34
print("first prefill, if the 00:18:34 line marks its end (inferred: 1 request running, 0.1 t/s generation, all 37481 tokens counted in that one window): %d to %d s after the cell start at 00:13:42, so about %.0f to %.0f tok/s (%d tokens)" % (f1 - 10 - t0, f1 - t0, 37481 / (f1 - t0), 37481 / (f1 - 10 - t0), 37481))
lo, hi = (23 * 60 + 24) - (18 * 60 + 34), (23 * 60 + 34) - (18 * 60 + 24)
print("second prefill: between %d and %d s, so about %.0f to %.0f tok/s (%d tokens)" % (lo, hi, 37486 / hi, 37486 / lo, 37486))
for line in lines(os.path.join(ENTRY, "runs", R["R5"], "artifacts", "cells", "interference_2x40k", "bench_rc.txt")):
    if line:
        print("bench_rc:", line)
print("bench.jsonl size in bytes:", os.path.getsize(art("R5", "cells", "interference_2x40k", "bench.jsonl")))

print("\n== amd-smi THROTTLE_STATUS of GPU 1 in the thermal logs of the cells (counts of samples; the label's cause is not recorded)")
def thermal(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    g1 = re.findall(r"GPU: 1\s+SOCKET_POWER: (\d+) W\s+THROTTLE_STATUS: (\w+)", t)
    thr = [int(p) for p, s in g1 if s == "THROTTLED"]
    j = [int(x) for x in re.findall(r"hwmon 0000:02:00.0 edge=\d+ junction=(\d+)", t)] + [int(float(x)) for x in re.findall(r"pub 0000:02:00.0 j=([\d.]+)", t)]
    g0 = sum(1 for p, s in re.findall(r"GPU: 0\s+SOCKET_POWER: (\d+) W\s+THROTTLE_STATUS: (\w+)", t) if s != "UNTHROTTLED")
    return "GPU1 samples %d, THROTTLED %d (socket power at those samples %s W), GPU0 not UNTHROTTLED %d, junction max %d C" % (len(g1), len(thr), thr, g0, max(j))
for c in ("single12k_cold", "sample_t0", "interference_2x40k"):
    print("R5", c, thermal(art("R5", "cells", c, "thermal.log")))
for f in sorted(os.listdir(os.path.join(ENTRY, "artifacts", "reference-thermal"))):
    print("reference", f, thermal(os.path.join(ENTRY, "artifacts", "reference-thermal", f)))
for k in ("R1", "R2", "R3", "R4", "R5"):
    t = open(art(k, "thermal.log"), encoding="utf-8", errors="replace").read()
    print(k, "run-level thermal.log: THROTTLED labels", len(re.findall(r"THROTTLE_STATUS: THROTTLED", t)), "| junction max", max(int(x) for x in re.findall(r"junction=(\d+)", t)), "C (hwmon)")
