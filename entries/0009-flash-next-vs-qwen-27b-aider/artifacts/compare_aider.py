#!/usr/bin/env python3
"""Recompute the shared-exercise comparison from four aider-per-exercise.tsv files.

Usage: compare_aider.py SDMA_ON.tsv SDMA_OFF_EARLIER.tsv QWEN27B.tsv SDMA_OFF_RERUN.tsv
Each tsv: exercise, outcome (P1, P2, F or -), duration_s, ...; lines starting with # are skipped.
Prints counts, exact two-sided McNemar tests and per-language counts.
"""
import sys
from math import comb

NAMES = ["on", "off", "qwen", "rerun"]


def load(path):
    d = {}
    for line in open(path, encoding="utf-8"):
        if line.startswith("#"):
            continue
        f = line.rstrip("\n").split("\t")
        if len(f) < 3 or f[0] == "exercise":
            continue
        if f[1] in ("P1", "P2", "F"):
            d[f[0]] = (f[1], float(f[2]))
    return d


def passed(o):
    return o in ("P1", "P2")


def mcnemar(a, b, S):
    x = sum(1 for e in S if passed(a[e][0]) and not passed(b[e][0]))
    y = sum(1 for e in S if passed(b[e][0]) and not passed(a[e][0]))
    n, k = x + y, min(x, y)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return x, y, round(p, 3)


def counts(r, S):
    return (sum(passed(r[e][0]) for e in S), sum(r[e][0] == "P1" for e in S),
            round(sum(r[e][1] for e in S) / len(S)))


R = dict(zip(NAMES, [load(p) for p in sys.argv[1:5]]))
S48 = set(R["on"]) & set(R["qwen"])
S43 = S48 & set(R["off"])
print("finished:", {k: len(v) for k, v in R.items()})
print("shared 48 (on, qwen):", len(S48), " shared 43 (on, off, qwen):", len(S43))
print("columns: passed within 2 tries, passed first try, mean seconds per exercise")
for nm, S, ks in (("own", None, NAMES), ("48", S48, ["on", "qwen"]), ("43", S43, ["on", "off", "qwen"])):
    for k in ks:
        print(nm, k, counts(R[k], S if S else set(R[k])))
print("rerun on the 55 the earlier off run finished:", counts(R["rerun"], set(R["off"])),
      "earlier run:", counts(R["off"], set(R["off"])))
print("rerun vs earlier on those 55 (passed only in rerun, only in earlier): ",
      mcnemar(R["rerun"], R["off"], set(R["off"]))[:2])
print("McNemar (first passes and second fails : second passes and first fails, p)")
print("on vs qwen 48", mcnemar(R["on"], R["qwen"], S48))
print("on vs qwen 43", mcnemar(R["on"], R["qwen"], S43))
print("off vs qwen 43", mcnemar(R["off"], R["qwen"], S43))
print("off vs on 43", mcnemar(R["off"], R["on"], S43))
print("per language (exercises, passes by run)")
for nm, S, ks in (("48", S48, ["on", "qwen"]), ("43", S43, ["on", "off", "qwen"])):
    for lang in sorted({e.split("/")[0] for e in S}):
        T = [e for e in S if e.startswith(lang + "/")]
        print(nm, lang, len(T), {k: sum(passed(R[k][e][0]) for e in T) for k in ks})
