#!/usr/bin/env python3
"""Recompute the figures of entry 0028 from files published in this repository.

Usage: python3 -I recompute.py <repo>/entries
Reads entry 0024's reference run and this entry's runs; writes nothing; prints every figure the README quotes
that is not copied from a harness summary. Needs only the Python standard library.
"""
import csv, datetime, json, statistics as st, sys
from math import comb
from pathlib import Path

ent = Path(sys.argv[1])
E28 = next(ent.glob("0028-*"))
REFD = next(ent.glob("0024-*")) / "runs/2026-12-12-fn-iq3-xxs-t10/artifacts/stage"
FIRST = E28 / "runs/2026-12-29-hix2-fba1ca4-aider-oom/artifacts/aider"
NEW = E28 / "runs/2026-12-30-hix2-patched-aider-60of60/artifacts/aider"
TTFT = E28 / "runs/2026-12-30-hix2-patched-aider-60of60/artifacts/ttft-per-request.tsv"


def rows(p):
    return [json.loads(l) for l in open(p)]


def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


print("== 1. wire records (requests as the client saw them)")
for name, p in (("REF (entry 0024, llama.cpp)", REFD / "wire_requests.jsonl"),
                ("NEW (second window)", NEW / "wire_requests.jsonl"),
                ("FIRST window (crashed)", FIRST / "wire_requests.jsonl")):
    r = rows(p)
    ok = [x for x in r if x.get("status_code") == 200]
    kinds = {}
    for x in r:
        k = str(x.get("status_code") or x.get("exception"))
        kinds[k] = kinds.get(k, 0) + 1
    to = [x["elapsed_s"] for x in r if x.get("exception") == "ReadTimeout"]
    ct = sum(x["completion_tokens"] for x in ok); el = sum(x["elapsed_s"] for x in ok)
    print("%s: %d attempts %s; HTTP 200 %d; completion tokens %d; summed elapsed %.1f s; "
          "tokens per elapsed s %.2f; median elapsed %.1f s; mean elapsed %.1f s; mean completion tokens %.0f; "
          "ReadTimeout %d (%.1f s); answers with no reasoning %d" % (
              name, len(r), kinds, len(ok), ct, el, ct / el, st.median(x["elapsed_s"] for x in ok), el / len(ok),
              ct / len(ok), len(to), sum(to), sum(1 for x in ok if not x["has_reasoning"])))

print("\n== 2. scores per exercise")


def from_results(p):
    d = {}
    for l in open(p):
        o = json.loads(l); t = o["result"]["tests_outcomes"]
        d[o["exercise"]] = (bool(t[0]), any(t), o["result"])
    return d


new = from_results(NEW / "aider-results.jsonl")
first = from_results(FIRST / "aider-results.jsonl")
ref = {}
for r in csv.DictReader(open(REFD / "exercise-results.tsv"), delimiter="\t"):
    ref[r["language"] + "/" + r["exercise"]] = (r["pass_try1"] == "1", r["pass_within_2"] == "1")
assert set(new) == set(ref)
print("NEW: %d exercises, passed within 2 tries %d, first try %d" % (len(new), sum(v[1] for v in new.values()), sum(v[0] for v in new.values())))
print("REF: %d exercises, passed within 2 tries %d, first try %d" % (len(ref), sum(v[1] for v in ref.values()), sum(v[0] for v in ref.values())))
print("FIRST window (partial, not a score): %d exercises finished, passed within 2 tries %d, first try %d" % (
    len(first), sum(v[1] for v in first.values()), sum(v[0] for v in first.values())))


def mcnemar(i):
    b = sum(1 for k in new if new[k][i] and not ref[k][i]); c = sum(1 for k in new if ref[k][i] and not new[k][i])
    n = b + c
    return b, c, min(1.0, 2 * sum(comb(n, j) for j in range(min(b, c) + 1)) / 2 ** n)


for lab, i in (("within 2 tries", 1), ("first try", 0)):
    b, c, p = mcnemar(i)
    print("%s: NEW only %d, REF only %d, exact two-sided McNemar p = %.3f" % (lab, b, c, p))
# first try without go/connect (a hix2-only first try pass; the reference lost that exercise to 2 API timeouts)
b = sum(1 for k in new if k != "go/connect" and new[k][0] and not ref[k][0]); c = sum(1 for k in new if k != "go/connect" and ref[k][0] and not new[k][0])
n = b + c
print("first try without go/connect (go/connect first try: NEW %s, REF %s): NEW only %d, REF only %d, exact two-sided McNemar p = %.3f" % (
    new["go/connect"][0], ref["go/connect"][0], b, c, min(1.0, 2 * sum(comb(n, j) for j in range(min(b, c) + 1)) / 2 ** n)))
print("main replies (chat_hashes entries) in NEW: %d; error outputs in NEW: %d" % (
    sum(len(v[2]["chat_hashes"]) for v in new.values()), sum(v[2]["num_error_outputs"] for v in new.values())))
print("main-reply completion tokens: NEW %d, REF (stats.txt) see 0024; ratio NEW/269376 = %.3f" % (
    sum(v[2]["completion_tokens"] for v in new.values()), sum(v[2]["completion_tokens"] for v in new.values()) / 269376))

print("\n== 3. time to first token and decode rate per request, from the server log (ttft-per-request.tsv, requests 4 onward)")
t = list(csv.DictReader(open(TTFT), delimiter="\t"))
tt = [float(x["ttft_s"]) for x in t]; dd = [float(x["decode_tok_s"]) for x in t]
print("%d requests; TTFT median %.1f s, p10 %.1f s, p90 %.1f s (linear interpolation), max %.1f s" % (
    len(t), st.median(tt), pct(tt, .1), pct(tt, .9), max(tt)))
print("decode per request: median %.1f tok/s, p10 %.1f, p90 %.1f, min %.1f, max %.1f" % (st.median(dd), pct(dd, .1), pct(dd, .9), min(dd), max(dd)))
for lo, hi in ((0, 2000), (2000, 4000), (4000, 8000), (8000, 10 ** 9)):
    s = [float(x["ttft_s"]) for x in t if lo <= int(x["prompt_tokens"]) < hi]
    print("prompt %d to %d tokens: %d requests, TTFT median %.1f s" % (lo, hi, len(s), st.median(s)))
print("completion tokens summed %d; prompt tokens summed %d" % (sum(int(x["completion_tokens"]) for x in t), sum(int(x["prompt_tokens"]) for x in t)))

print("\n== 4. answers without reasoning, and which wire rows are main replies")
nw = [x for x in rows(NEW / "wire_requests.jsonl") if x.get("status_code") == 200]
no = [x for x in nw if not x["has_reasoning"]]
print("answers without reasoning: %d of %d; reasoning_chars values among them: %s; completion tokens %d to %d" % (
    len(no), len(nw), sorted(set(x["reasoning_chars"] for x in no)), min(x["completion_tokens"] for x in no), max(x["completion_tokens"] for x in no)))
pairs = {}
for x in no:
    pairs[(x["prompt_tokens"], x["completion_tokens"])] = pairs.get((x["prompt_tokens"], x["completion_tokens"]), 0) + 1
print("the %d answers without reasoning hold %d distinct (prompt, completion) token pairs; %d pairs occur more than once (at most %d times); %d answers repeat an earlier pair" % (
    len(no), len(pairs), sum(1 for v in pairs.values() if v > 1), max(pairs.values()), sum(v - 1 for v in pairs.values())))
f1 = [x for x in rows(FIRST / "wire_requests.jsonl") if x.get("status_code") == 200]
f1no = [x for x in f1 if not x["has_reasoning"]]
print("FIRST window (unpatched, uninstrumented): answers without reasoning %d of %d HTTP 200; reasoning_chars values %s; completion tokens %d to %d" % (
    len(f1no), len(f1), sorted(set(x["reasoning_chars"] for x in f1no)), min(x["completion_tokens"] for x in f1no), max(x["completion_tokens"] for x in f1no)))
ft = {}
for l in list(open(NEW / "exercise_finish_times.tsv"))[1:]:
    e, f, d = l.split("\t"); ft[e] = (float(f), float(d))
t0 = datetime.datetime.strptime(open(NEW / "start_utc.txt").read().strip(), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
used = []; unmatched = []
for ex, (f, d) in sorted(ft.items(), key=lambda x: x[1][0]):
    r = new[ex][2]; k = len(r["chat_hashes"]); P = r["prompt_tokens"]; C = r["completion_tokens"]
    lo, hi = t0 + f - d - 60, t0 + f + 5
    cand = [(i, x) for i, x in enumerate(nw) if lo <= x["t"] and x["t"] + x["elapsed_s"] <= hi]
    states = {(0, 0, 0): [()]}
    for i, x in cand:
        add = {}
        for (c, p, cc), lst in states.items():
            if c < k and p + x["prompt_tokens"] <= P and cc + x["completion_tokens"] <= C:
                add.setdefault((c + 1, p + x["prompt_tokens"], cc + x["completion_tokens"]), []).extend([s + (i,) for s in lst][:5])
        for key, lst in add.items():
            states.setdefault(key, []).extend(lst[:5])
        if len(states) > 400000:
            break
    sols = states.get((k, P, C), [])
    if len(sols) == 1:
        used.extend(sols[0])
    else:
        unmatched.append((ex, k, len(sols)))
mr = [nw[i] for i in used]
print("exercises whose main replies match one set of wire rows exactly (prompt and completion token sums, time window): %d of 60 (%d main replies); main replies without reasoning among them: %d; smallest reasoning among them %d characters" % (
    60 - len(unmatched), len(mr), sum(1 for x in mr if not x["has_reasoning"]), min(x["reasoning_chars"] for x in mr)))
print("exercises not matched by this script (%d, main replies %d): %s" % (len(unmatched), sum(u[1] for u in unmatched), ", ".join("%s (%d replies)" % (u[0], u[1]) for u in unmatched)))
rest = [x for i, x in enumerate(nw) if i not in set(used)]
print("remaining answers: %d, of which without reasoning %d (all %d no-reasoning answers fall outside the matched main replies: %s)" % (
    len(rest), sum(1 for x in rest if not x["has_reasoning"]), len(no), all(x not in mr for x in no)))
