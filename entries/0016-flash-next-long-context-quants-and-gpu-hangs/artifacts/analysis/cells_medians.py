#!/usr/bin/env python3
"""Recompute the matrix-cell medians of the M runs from the client rows.

usage: python3 cells_medians.py <run folder> [<run folder> ...]
Reads <run folder>/artifacts/cells/bench_cold.jsonl and bench_warm.jsonl. Rows with status other
than "ok" are dropped; in warm cells seed 0 (the primer) is excluded. Aggregate = completion tokens of
one call divided by the call's wall time (last end minus first start), median over calls.
For four-stream cells it also prints the FINDINGS.md column "mean warm multi-stream TTFT": the mean
first-token time of each call, then the median over calls, rounded half up to 0.01 s.
"""
from decimal import Decimal, ROUND_HALF_UP
import json
import statistics as st
import sys
from pathlib import Path

for run in sys.argv[1:]:
    for name, mode in (("bench_cold.jsonl", "cold"), ("bench_warm.jsonl", "warm")):
        rows = [json.loads(line) for line in open(Path(run) / "artifacts" / "cells" / name)]
        for conc in (1, 4):
            rs = [r for r in rows if r["conc"] == conc and r["status"] == "ok" and (mode == "cold" or r["seed"] != 0)]
            calls = {}
            for r in rs:
                calls.setdefault(r["seed"], []).append(r)
            agg = [sum(x["completion_tokens"] for x in v) / (max(x["end"] for x in v) - min(x["start"] for x in v))
                   for v in calls.values()]
            print("%s %s x%d rows %d ttft_s %.2f decode_tps %.2f aggregate_tps %.1f cache_n_min %d" % (
                Path(run).name, mode, conc, len(rs), st.median(r["ttft_s"] for r in rs),
                st.median(r["decode_tps"] for r in rs), st.median(agg), min(r["timings"]["cache_n"] for r in rs)))
            if conc == 4:
                m = st.median(sum(x["ttft_s"] for x in v) / len(v) for v in calls.values())
                print("    median over calls of the per-call mean first token: %s s" % Decimal(str(m)).quantize(Decimal("0.01"), ROUND_HALF_UP))
