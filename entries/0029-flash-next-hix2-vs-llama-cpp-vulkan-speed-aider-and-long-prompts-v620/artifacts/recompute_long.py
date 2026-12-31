#!/usr/bin/env python3
"""Recompute the figures of the long-prompt run of entry 0029 from the published files.

Usage: python3 -I recompute_long.py <entry folder>
Reads runs/2026-12-30-hix2-long/artifacts/arm-{L,V,K,X}/cells/<cell>/{rows.jsonl,cell.json,poll.jsonl}, the arms'
resources.json and the sampler. Writes nothing; prints every figure of the Results table of the README that is not
copied from a harness file. Python standard library only. One seed per cell: no spread exists.
"""
import gzip, json, re, statistics as st, sys
from pathlib import Path

A = Path(sys.argv[1]) / "runs/2026-12-30-hix2-long/artifacts"
CELLS = ["single96_cold_s1", "single96_warm_s1", "single128_cold_s1", "x4_60_cold_s1", "x4_96_cold_s1", "x4_96_warm_s1",
         "x4_128_cold_s1", "single189_cold_s1", "x4_189_cold_s1", "short_during_long_prefill_s1"]


def rows(arm, cell):
    p = A / ("arm-%s/cells/%s/rows.jsonl" % (arm, cell))
    return [json.loads(l) for l in open(p)] if p.exists() else None


def f1(x):
    return "%.1f" % x


print("== 1. per cell and arm (one seed). ok = request answered to its max_tokens; NOT_WARM = a warm row where a stream reused under half of its prompt")
res = {}
for cell in CELLS:
    if cell.startswith("short_during"):
        continue
    for arm in "LVKX":
        r = rows(arm, cell)
        if r is None:
            continue
        ok = [x for x in r if x["status"] == "ok"]
        warm = "warm" in cell
        notwarm = warm and any((x.get("cached_tokens") or 0) < 0.5 * (x.get("prompt_tokens") or 1) for x in ok)
        cj = json.load(open(A / ("arm-%s/cells/%s/cell.json" % (arm, cell))))
        wall = cj["batch_wall_s"]
        tok = sum(x["completion_tokens"] for x in ok)
        d = {"statuses": sorted(x["status"] for x in r), "ok": len(ok), "of": len(r), "wall": wall,
             "ttft": [x["ttft_s"] for x in ok], "decode": [x["decode_tps"] for x in ok], "needles": [x["needles_right"] for x in ok],
             "cached": [x.get("cached_tokens") for x in r], "prompt": [x.get("prompt_tokens") for x in r],
             "agg": tok / wall if ok else None, "notwarm": notwarm, "first_tokens_of_failed": sorted(x["ttft_s"] for x in r if x["status"] != "ok" and x.get("ttft_s"))}
        res[(arm, cell)] = d
        if notwarm:
            print("%-18s %s ok %d/%d; NOT_WARM, warm figures withheld: cached tokens %s of prompts %s; needles %s%s" % (
                cell, arm, len(ok), len(r), d["cached"], d["prompt"], d["needles"],
                ("; read only as a second cold prefill of the same prompt: first token %.1f s against %.1f s in the cold cell" % (d["ttft"][0], res[(arm, "single96_cold_s1")]["ttft"][0])) if cell == "single96_warm_s1" else ""))
            continue
        print("%-18s %s ok %d/%d statuses %s; first token median %s max %s s; decode per stream %s (median %s) t/s; aggregate %s t/s; wall %.1f s; cached %s; prompt %s..%s; needles %s%s" % (
            cell, arm, len(ok), len(r), sorted(set(d["statuses"])), f1(st.median(d["ttft"])) if ok else "NA", f1(max(d["ttft"])) if ok else "NA",
            [round(v, 2) for v in d["decode"]], ("%.2f" % st.median(d["decode"])) if ok else "NA", ("%.2f" % d["agg"]) if ok else "NA", wall, d["cached"],
            min([p for p in d["prompt"] if p] or [0]), max([p for p in d["prompt"] if p] or [0]), d["needles"],
            ("; first tokens of streams that then failed: %s" % d["first_tokens_of_failed"]) if d["first_tokens_of_failed"] else ""))

print("\n== 1b. prefill rate of the cold single-stream cells (prompt tokens over first token) and of the first stream of the four-stream cells")
for cell in ("single96_cold_s1", "single128_cold_s1", "single189_cold_s1"):
    for arm in "LVKX":
        if (arm, cell) in res:
            d = res[(arm, cell)]
            print("%-18s %s %.0f prefill t/s (%s tokens in %.1f s)" % (cell, arm, d["prompt"][0] / d["ttft"][0], d["prompt"][0], d["ttft"][0]))
for cell in ("x4_60_cold_s1", "x4_96_cold_s1", "x4_128_cold_s1", "x4_189_cold_s1"):
    for arm in "VKX":
        if (arm, cell) in res:
            r = rows(arm, cell)
            tot = sum(x["prompt_tokens"] for x in r); last = max(x["ttft_s"] for x in r)
            print("%-18s %s four prompts %s tokens, last first token at %.1f s: %.0f prefill t/s (sum of prompts over the last first token; decoders were running for most of it)" % (cell, arm, "{:,}".format(tot), last, tot / last))
print("VRAM left at the arm peaks, of 31.98 GiB per card (34342961152 bytes): see section 8")

print("\n== 2. rules of the plan (C3 = median decode of the four streams at least 5.0 t/s on cold and on warm; the warm half is only evaluated on a warm cell)")
for arm in "VK":
    c = st.median(res[(arm, "x4_96_cold_s1")]["decode"])
    w = res[(arm, "x4_96_warm_s1")]
    print("R1 four at 96K, %s: cold median decode %.3f t/s (bar 5.0, MISS); warm cell NOT_WARM=%s (cached %s), so no warm value counts" % (arm, c, w["notwarm"], w["cached"]))
print("R2 four at 128K, K: cold median decode %.3f t/s (MISS)" % st.median(res[("K", "x4_128_cold_s1")]["decode"]))
print("R2b four at 189K, X: cold median decode %.3f t/s (MISS)" % st.median(res[("X", "x4_189_cold_s1")]["decode"]))
for arm in "VK":
    s = res[(arm, "single96_cold_s1")]; l = res[("L", "single96_cold_s1")]
    print("R3 single96 cold, %s against L: first token ratio %.3f (bar at most 0.90), decode ratio %.4f (bar at least 1.10); x4_60 L answered %d of %d, so R3 is not comparable" % (
        arm, s["ttft"][0] / l["ttft"][0], s["decode"][0] / l["decode"][0], res[("L", "x4_60_cold_s1")]["ok"], res[("L", "x4_60_cold_s1")]["of"]))

print("\n== 3. K against V (first token, decode, wall; cold cells)")
for cell in ("single96_cold_s1", "single128_cold_s1", "x4_60_cold_s1", "x4_96_cold_s1"):
    v, k = res[("V", cell)], res[("K", cell)]
    print("%-18s first token %.3f  decode %.3f  wall %.3f (K divided by V; medians)" % (cell, st.median(k["ttft"]) / st.median(v["ttft"]), st.median(k["decode"]) / st.median(v["decode"]), k["wall"] / v["wall"]))

print("\n== 4. x4 cells, per interval of the 10 s polls (hix2 counters): decode steps and prefill tokens")
for arm, cell in (("V", "x4_96_cold_s1"), ("K", "x4_96_cold_s1"), ("K", "x4_128_cold_s1"), ("X", "x4_189_cold_s1")):
    r = rows(arm, cell)
    t0 = min(x["t_send_epoch"] for x in r)
    first = {x["stream"]: x["ttft_s"] for x in r}; end = {x["stream"]: x["end_s"] for x in r}
    last_first = max(first.values())
    prev = None; mixed = []; solo = []
    for l in open(A / ("arm-%s/cells/%s/poll.jsonl" % (arm, cell))):
        p = json.loads(l)
        m = {x.split()[0]: float(x.split()[1]) for x in p["metrics"] if x.startswith("hix2_") and "{" not in x}
        t = p["t"] - t0
        if prev is not None:
            dt = t - prev[0]; dp = m["hix2_prefill_tokens_computed_total"] - prev[1]["hix2_prefill_tokens_computed_total"]; ds = m["hix2_decode_steps_total"] - prev[1]["hix2_decode_steps_total"]
            decoders = sum(1 for s in first if first[s] <= prev[0] and end[s] >= t)
            prefilling = any(first[s] > t for s in first)
            if prefilling and decoders >= 1 and dp > 0 and ds > 0:
                mixed.append((ds / dt, dp / ds, dp / dt, decoders))
            if prefilling and decoders == 0 and dp > 0:
                solo.append(dp / dt)
        prev = (t, m)
    print("%s %s: %d polls with a prefilling stream and at least one decoder: median %.2f decode steps/s, median %.0f prefill tokens per step, median %.0f prefill tokens/s; %d polls with prefill and no decoder: median %.0f prefill tokens/s" % (
        arm, cell, len(mixed), st.median(x[0] for x in mixed), st.median(x[1] for x in mixed), st.median(x[2] for x in mixed), len(solo), st.median(solo) if solo else float("nan")))
print("\n== 5. most decoders at once, and time with two or more decoders and no stream still prefilling (from first token and end of each stream)")
for arm, cell in (("V", "x4_60_cold_s1"), ("V", "x4_96_cold_s1"), ("K", "x4_60_cold_s1"), ("K", "x4_96_cold_s1"), ("K", "x4_128_cold_s1"), ("X", "x4_189_cold_s1")):
    r = rows(arm, cell)
    first = {x["stream"]: x["ttft_s"] for x in r}; end = {x["stream"]: x["end_s"] for x in r}
    last_first = max(first.values())
    pts = sorted(set(list(first.values()) + list(end.values())))
    most = 0; free2 = 0.0
    for a, b in zip(pts, pts[1:]):
        mid = (a + b) / 2
        n = sum(1 for s in first if first[s] <= mid <= end[s])
        most = max(most, n)
        if n >= 2 and mid >= last_first:
            free2 += b - a
    print("%s %s: at most %d streams decoding at once; %.1f s with two or more decoding and no stream still prefilling" % (arm, cell, most, free2))

print("\n== 6. L x4 failures: slot sizes from the llama.cpp log (published as server.log.gz)")
log = gzip.open(A / "arm-L/server.log.gz", "rt").read().splitlines()
for i, l in enumerate(log):
    if "selected slot by LRU, n_tokens = 98670" in l or "selected slot by LRU, n_tokens = 131458" in l or ("cached n_tokens = 30720" in l and "task 1472" in l) or ("Context size has been exceeded. off = 1296" in l):
        print("  log line %d: %s" % (i + 1, re.sub(r"^\S+ ", "", l)[:150]))
print("  98,670 + 131,458 + 30,720 + 1,296 = %d (n_ctx 262,144)" % (98670 + 131458 + 30720 + 1296))
n_err = sum(1 for l in log if "failed to find a memory slot" in l)
print("  'failed to find a memory slot' lines in the whole L arm: %d" % n_err)

print("\n== 7. short prompt during a long prefill (a 2K prompt sent 10 s after a 98K prompt)")
for arm in "LVK":
    r = rows(arm, "short_during_long_prefill_s1")
    cj = json.load(open(A / ("arm-%s/cells/short_during_long_prefill_s1/cell.json" % arm)))
    ov = cj["short_during_long"]["overlap"]
    base, lng, over = r
    print("%s: short alone first token %.2f s; short during long prefill first token %.2f s (wait over baseline %.2f s); long first token %.2f s; short decode %.2f t/s (alone %.2f); short first token minus long first token %+.2f s; send gap %.3f s; overlap valid %s, margin %.2f s; cached tokens %s; prompt tokens alone %s, long %s, during %s; max_tokens %s; alone and during prompts are the same prompt: %s" % (
        arm, base["ttft_s"], over["ttft_s"], over["ttft_s"] - base["ttft_s"], lng["ttft_s"], over["decode_tps"], base["decode_tps"], ov["short_first_minus_long_first_s"], ov["gap_s"], ov["valid"], ov["margin_s"], [x.get("cached_tokens") for x in r], base["prompt_tokens"], lng["prompt_tokens"], over["prompt_tokens"], [x.get("max_tokens") for x in r], base["prompt_sha256"] == over["prompt_sha256"]))

print("\n== 8. sampler and arm resources (resources.json is the harness's own reduction of sampler.jsonl.gz)")
smp = [json.loads(l) for l in gzip.open(A / "sampler.jsonl.gz", "rt")]
for arm in "LVKX":
    r = json.load(open(A / ("arm-%s/resources.json" % arm)))
    t0, t1 = r["start_epoch"], r["end_epoch"]
    w = [s for s in smp if t0 <= s["t"] <= t1]
    vr = [max(s["gpu"][c]["vram_used"] for s in w) / 2 ** 20 for c in (0, 1)]
    gt = [max(s["gpu"][c]["gtt_used"] for s in w) / 2 ** 20 for c in (0, 1)]
    ma = min(s["mem"]["avail_kb"] for s in w) / 2 ** 20
    print("%s: sampler peak VRAM %.0f / %.0f MiB (%.2f / %.2f GiB of 31.98), peak GTT %.0f / %.0f MiB, lowest MemAvailable %.1f GiB; resources.json VRAM peak %s, GTT peak %s, power peak %s W, junction peak %s C" % (
        arm, vr[0], vr[1], vr[0] / 1024, vr[1] / 1024, gt[0], gt[1], ma,
        [r["cards"][c]["vram_used_mib_peak"] for c in ("card0", "card1")], [r["cards"][c]["gtt_used_mib_peak"] for c in ("card0", "card1")],
        [r["cards"][c]["power_w_peak"] for c in ("card0", "card1")], [r["cards"][c]["temp_junction_c_peak"] for c in ("card0", "card1")]))

print("\n== 9. hix2 counters per cell (snap_after minus snap_before) and first-token order of the four-stream cells")
for arm in "VKX":
    for cell in CELLS:
        p = A / ("arm-%s/cells/%s/snap_before.json" % (arm, cell))
        if not p.exists():
            continue
        b = json.load(open(p))["metrics"]; a = json.load(open(A / ("arm-%s/cells/%s/snap_after.json" % (arm, cell))))["metrics"]
        keys = ("hix2_requests_preempted_total", "hix2_requests_cancelled_total", "hix2_radix_blocks_evicted_total", "hix2_prefill_tokens_saved_total", "hix2_radix_hits_total")
        errs = sum(a.get('hix2_http_errors_total{code="%s"}' % c, 0) - b.get('hix2_http_errors_total{code="%s"}' % c, 0) for c in ("400", "413", "422", "500"))
        d = {k.replace("hix2_", "").replace("_total", ""): int(a[k] - b[k]) for k in keys}
        extra = ""
        if cell.startswith("x4_"):
            r = rows(arm, cell)
            order = sorted((x["ttft_s"], x["stream"]) for x in r)
            gaps = [round(order[i + 1][0] - order[i][0], 1) for i in range(len(order) - 1)]
            extra = "; first tokens in order %s s, gaps %s s; pool blocks free at the end %d of %d" % ([round(t, 1) for t, _ in order], gaps, a["hix2_kv_blocks_free"], a["hix2_kv_blocks_total"])
        print("%s %-18s %s; http errors %d%s" % (arm, cell, d, errs, extra))
