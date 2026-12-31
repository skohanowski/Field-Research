#!/usr/bin/env python3
"""Recompute the aider figures of entry 0029 from files published in this repository.

Usage: python3 -I recompute_aider.py <repo>/entries
Reads this entry's run 2026-12-30-aider3-chunk256-hix2 (N), entry 0028's scored run (P, patched binary with the KV
trace on, default chunk) and entry 0024's reference run 2026-12-12-fn-iq3-xxs-t10 (R, llama.cpp UD-IQ3_XXS). Writes
nothing. The first-token table is made from N's full server log with the same pattern as 0028's extract_ttft.py
(requests 1 to 3 dropped) and is compared with 0028's ttft-per-request.tsv for P. Python standard library only.
"""
import csv, json, re, statistics as st, sys
from math import comb
from pathlib import Path

ent = Path(sys.argv[1])
E29 = next(ent.glob("0029-*")); E28 = next(ent.glob("0028-*")); E24 = next(ent.glob("0024-*"))
N = E29 / "runs/2026-12-30-aider3-chunk256-hix2/artifacts"
P = E28 / "runs/2026-12-30-hix2-patched-aider-60of60/artifacts"
R = E24 / "runs/2026-12-12-fn-iq3-xxs-t10/artifacts/stage"


def rows(p):
    return [json.loads(l) for l in open(p)]


def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def mcnemar(a, b, i):
    x = sum(1 for k in a if a[k][i] and not b[k][i]); y = sum(1 for k in a if b[k][i] and not a[k][i]); n = x + y
    return x, y, min(1.0, 2 * sum(comb(n, j) for j in range(min(x, y) + 1)) / 2 ** n) if n else 1.0


def from_results(p):
    d = {}
    for l in open(p):
        o = json.loads(l); t = o["result"]["tests_outcomes"]
        d[o["exercise"]] = (bool(t[0]), any(t), o["result"])
    return d


print("== 1. scores per exercise (passed first try, passed within 2 tries)")
n = from_results(N / "aider/aider-results.jsonl"); p = from_results(P / "aider/aider-results.jsonl")
r = {}
for row in csv.DictReader(open(R / "exercise-results.tsv"), delimiter="\t"):
    r[row["language"] + "/" + row["exercise"]] = (row["pass_try1"] == "1", row["pass_within_2"] == "1")
assert set(n) == set(p) == set(r), "exercise sets differ"
for lab, d in (("N (this entry, chunk 256, clean build)", n), ("P (0028, chunk default, trace build)", p), ("R (0024, llama.cpp UD-IQ3_XXS)", r)):
    print("%s: %d exercises, within 2 tries %d, first try %d" % (lab, len(d), sum(v[1] for v in d.values()), sum(v[0] for v in d.values())))
for la, a, lb, b in (("N", n, "P", p), ("N", n, "R", r), ("P", p, "R", r)):
    for lab, i in (("within 2 tries", 1), ("first try", 0)):
        x, y, pv = mcnemar(a, b, i)
        print("%s against %s, %s: %s only %d, %s only %d, exact two-sided McNemar p = %.3f" % (la, lb, lab, la, x, lb, y, pv))
x = sum(1 for k in n if k != "go/connect" and n[k][0] and not r[k][0]); y = sum(1 for k in n if k != "go/connect" and r[k][0] and not n[k][0])
print("N against R, first try, without go/connect (N first try %s, R first try %s): N only %d, R only %d" % (n["go/connect"][0], r["go/connect"][0], x, y))
print("error outputs: N %d, P %d; main replies (chat_hashes): N %d, P %d; main-reply completion tokens N %d, P %d" % (
    sum(v[2]["num_error_outputs"] for v in n.values()), sum(v[2]["num_error_outputs"] for v in p.values()),
    sum(len(v[2]["chat_hashes"]) for v in n.values()), sum(len(v[2]["chat_hashes"]) for v in p.values()),
    sum(v[2]["completion_tokens"] for v in n.values()), sum(v[2]["completion_tokens"] for v in p.values())))

print("\n== 2. wire records (requests as the client saw them)")
for name, path in (("N", N / "aider/wire_requests.jsonl"), ("P", P / "aider/wire_requests.jsonl"), ("R", E24 / "runs/2026-12-12-fn-iq3-xxs-t10/artifacts/stage/wire_requests.jsonl")):
    w = rows(path)
    ok = [x for x in w if x.get("status_code") == 200]
    kinds = {}
    for x in w:
        k = str(x.get("status_code") or x.get("exception")); kinds[k] = kinds.get(k, 0) + 1
    to = [x["elapsed_s"] for x in w if x.get("exception") == "ReadTimeout"]
    ct = sum(x["completion_tokens"] for x in ok); el = sum(x["elapsed_s"] for x in ok)
    nr = sum(1 for x in ok if not x["has_reasoning"])
    print("%s: %d attempts %s; HTTP 200 %d; completion tokens %d; summed elapsed %.0f s; completion tokens per elapsed s %.2f; median elapsed %.1f s; mean %.1f s; p90 %.1f s; max %.0f s; ReadTimeout %d (%.0f s); answers without reasoning %d of %d" % (
        name, len(w), kinds, len(ok), ct, el, ct / el, st.median(x["elapsed_s"] for x in ok), el / len(ok), pct([x["elapsed_s"] for x in ok], .9), max(x["elapsed_s"] for x in ok), len(to), sum(to), nr, len(ok)))
no = [x for x in rows(N / "aider/wire_requests.jsonl") if x.get("status_code") == 200 and not x["has_reasoning"]]
print("N answers without reasoning: %d, reasoning_chars values %s, completion tokens %d to %d" % (len(no), sorted(set(x["reasoning_chars"] for x in no)), min(x["completion_tokens"] for x in no), max(x["completion_tokens"] for x in no)))

print("\n== 3. time to first token and decode per request, from the server logs (requests 1 to 3 dropped)")
rx = re.compile(r"^\[hix2-serve\] req=(\d+) (\S+) prompt=(\d+) gen=(\d+) finish=(\S+) ttft=([\d.]+)ms total=([\d.]+)ms dec=([\d.]+)tok/s")
t = []
for l in open(N / "full-server-log.txt", errors="replace"):
    m = rx.match(l)
    if m and int(m[1]) > 3:
        t.append((int(m[3]), int(m[4]), m[5], float(m[6]) / 1000, float(m[8])))
tt = [x[3] for x in t]; dd = [x[4] for x in t]
print("N: %d requests; first token median %.1f s, p10 %.1f, p90 %.1f, max %.1f; decode per request median %.1f tok/s, p10 %.1f, p90 %.1f, min %.1f, max %.1f" % (
    len(t), st.median(tt), pct(tt, .1), pct(tt, .9), max(tt), st.median(dd), pct(dd, .1), pct(dd, .9), min(dd), max(dd)))
for lo, hi in ((0, 2000), (2000, 4000), (4000, 8000), (8000, 10 ** 9)):
    s = [x[3] for x in t if lo <= x[0] < hi]
    print("  N prompt %d to %d tokens: %d requests, first token median %.1f s" % (lo, hi, len(s), st.median(s)))
big = [x[4] for x in t if x[0] >= 4000]
print("  N requests with 4,000 or more prompt tokens: %d, decode median %.1f tok/s" % (len(big), st.median(big)))
tp = list(csv.DictReader(open(P / "ttft-per-request.tsv"), delimiter="\t"))
ttp = [float(x["ttft_s"]) for x in tp]; dp = [float(x["decode_tok_s"]) for x in tp]
print("P (0028's table): %d requests; first token median %.1f s, p10 %.1f, p90 %.1f, max %.1f; decode median %.1f tok/s, p10 %.1f, p90 %.1f" % (
    len(tp), st.median(ttp), pct(ttp, .1), pct(ttp, .9), max(ttp), st.median(dp), pct(dp, .1), pct(dp, .9)))
print("N log: cancel lines %d, [WARN] or [ERROR] lines %d" % (sum(1 for l in open(N / "full-server-log.txt", errors="replace") if "cancel" in l.lower()), sum(1 for l in open(N / "full-server-log.txt", errors="replace") if "[WARN]" in l or "[ERROR]" in l)))
