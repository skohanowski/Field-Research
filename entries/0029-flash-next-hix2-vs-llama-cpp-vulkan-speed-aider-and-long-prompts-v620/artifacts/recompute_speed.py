#!/usr/bin/env python3
"""Recompute the figures of the speed run of entry 0029 from the published per-request rows.

Usage: python3 -I recompute_speed.py <entry folder>
Reads runs/2026-12-30-hix2-speed/artifacts/arm-{L,H,T}/std/<cell>/bench.jsonl; writes nothing; prints the table of
Results (medians as in method/README.md: all ok rows of a cold cell, seeds 1 to 3 of a warm cell; four-stream
per-stream values pooled over streams, aggregate and batch wall medians over batches; first token mean and worst
per batch, then the median over batches). Python standard library only.
"""
import json, statistics as st, sys
from pathlib import Path

root = Path(sys.argv[1]) / "runs/2026-12-30-hix2-speed/artifacts"


def rows(arm, cell):
    return [json.loads(l) for l in open(root / ("arm-%s/std/%s/bench.jsonl" % (arm, cell)))]


def rng(v):
    return "%.2f (%.2f-%.2f)" % (st.median(v), min(v), max(v))


def single(arm, cell, warm):
    r = [x for x in rows(arm, cell) if x["status"] == "ok" and (x["seed"] >= 1 if warm else True)]
    d = [x["decode_tps"] for x in r]; t = [x["ttft_s"] for x in r]; n = [x["usage"]["completion_tokens"] for x in r]
    c = [x["usage"]["prompt_tokens_details"]["cached_tokens"] for x in r]; p = [x["usage"]["prompt_tokens"] for x in r]
    print("  %-6s %-14s rows %d decode %s first token %s s; cached %s; prompt %s; completion tokens %s; prefill t/s (median prompt / median first token, cold only) %s" % (
        arm, cell, len(r), rng(d), rng(t), c, p, n, "%.0f" % (st.median(p) / st.median(t)) if not warm else "-"))


def x4(arm, cell, warm):
    r = [x for x in rows(arm, cell) if x["status"] == "ok" and (x["seed"] >= 1 if warm else True)]
    seeds = sorted({x["seed"] for x in r})
    walls, aggs, means, worsts, toks, short = [], [], [], [], [], []
    for s in seeds:
        b = [x for x in r if x["seed"] == s]
        wall = max(x["end"] for x in b) - min(x["start"] for x in b)
        tok = sum(x["usage"]["completion_tokens"] for x in b)
        walls.append(wall); aggs.append(tok / wall); toks.append(tok)
        means.append(st.mean(x["ttft_s"] for x in b)); worsts.append(max(x["ttft_s"] for x in b))
        short += [x["usage"]["completion_tokens"] for x in b if x["finish_reason"] != "length"]
    d = [x["decode_tps"] for x in r]
    c = [x["usage"]["prompt_tokens_details"]["cached_tokens"] for x in r]
    print("  %-6s %-8s batches %d rows %d per-stream decode %s; aggregate %s t/s; batch wall %s s; first token mean/worst (median over batches) %.2f / %.2f s; completion tokens per batch %s; rows not ended by length %s; cached tokens median %s" % (
        arm, cell, len(seeds), len(r), rng(d), rng(aggs), rng(walls), st.median(means), st.median(worsts), toks, short, st.median(c)))


def inter(arm):
    r = rows(arm, "interference_2x40k_cold")
    print("  %-6s interference_2x40k_cold" % arm)
    for s in sorted({x["seed"] for x in r}):
        b = {x["stream"]: x for x in r if x["seed"] == s}
        s0, s1 = b[0], b[1]
        t_both = max(s0["ttft_s"], (s1["start"] - s0["start"]) + s1["ttft_s"])
        wall = max(s0["end"], s1["end"]) - s0["start"]
        print("    seed %d: stream0 first token %.1f s; stream1 first token (from its send) %.1f s; time to both first tokens %.1f s; stream0 decode while stream1 prefills %.2f t/s (coverage %.2f of stream1's prefill time, status %s); stream1 decode %.1f t/s; call wall %.1f s; completion tokens %d, %d; prompt tokens %d, %d" % (
            s, s0["ttft_s"], s1["ttft_s"], t_both, s0["overlap_decode_tps"] or float("nan"), s0["coverage"] or 0, s0["status"], s1["decode_tps"], wall,
            s0["usage"]["completion_tokens"], s1["usage"]["completion_tokens"], s0["usage"]["prompt_tokens"], s1["usage"]["prompt_tokens"]))
        print("             stream1 overlap_decode_tps %s coverage %s status %s" % (s1["overlap_decode_tps"], s1["coverage"], s1["status"]))


print("== single stream, 12k prompts")
for arm in "LHT":
    single(arm, "single12k_cold", False)
    single(arm, "single12k_warm", True)
print("== four streams, 12k prompts")
for arm in "LHT":
    x4(arm, "x4_cold", False)
    x4(arm, "x4_warm", True)
print("== two 40k prompts, second sent at the first one's first token")
for arm in "LHT":
    inter(arm)
print("== derived")
r = rows("L", "x4_cold")
for sd in sorted({x["seed"] for x in r}):
    b = [x for x in r if x["seed"] == sd]
    wall = max(x["end"] for x in b) - min(x["start"] for x in b)
    last = max(b, key=lambda x: x["end"])
    print("  L x4_cold batch %d: wall %.1f s, last stream to end had %d completion tokens (finish %s), batch tokens %d, aggregate %.2f t/s, at 1600 tokens %.2f t/s" % (
        sd, wall, last["usage"]["completion_tokens"], last["finish_reason"], sum(x["usage"]["completion_tokens"] for x in b),
        sum(x["usage"]["completion_tokens"] for x in b) / wall, 1600 / wall))
def med(arm, cell, key, warm, f):
    v = [f(x) for x in rows(arm, cell) if x["status"] == "ok" and (x["seed"] >= 1 if warm else True)]
    return st.median(v)
for cell, warm in (("single12k_cold", False), ("single12k_warm", True), ("x4_cold", False), ("x4_warm", True)):
    for k, f in (("decode", lambda x: x["decode_tps"]), ("first token", lambda x: x["ttft_s"])):
        l = med("L", cell, k, warm, f)
        print("  %s %s: H/L %.3f T/L %.3f (L %.2f, H %.2f, T %.2f)" % (cell, k, med("H", cell, k, warm, f) / l, med("T", cell, k, warm, f) / l, l, med("H", cell, k, warm, f), med("T", cell, k, warm, f)))
inter_l = {}
for arm in "LHT":
    rr = rows(arm, "interference_2x40k_cold")
    out = []
    for sd in (0, 1):
        b = {x["stream"]: x for x in rr if x["seed"] == sd}
        out.append(max(b[0]["ttft_s"], b[1]["start"] - b[0]["start"] + b[1]["ttft_s"]))
    inter_l[arm] = out
for arm in "HT":
    print("  time to both first tokens, %s against L: seed 0 %.3f, seed 1 %.3f (so %.1f and %.1f percent sooner for 'faster by')" % (
        arm, inter_l[arm][0] / inter_l["L"][0], inter_l[arm][1] / inter_l["L"][1], 100 * (1 - inter_l[arm][0] / inter_l["L"][0]), 100 * (1 - inter_l[arm][1] / inter_l["L"][1])))
