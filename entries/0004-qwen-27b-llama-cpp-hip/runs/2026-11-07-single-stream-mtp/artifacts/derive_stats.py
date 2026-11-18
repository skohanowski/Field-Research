#!/usr/bin/env python3
"""Summarise client rows (bench.jsonl style, one JSON object per line).

usage: derive_stats.py FILE [--runs 1,2] [--streams 0] [--exclude-primer]

Prints one JSON object with medians and ranges over the selected rows. Rows are
selected by the `run` and `stream` fields of the client row. Acceptance is
draft_n_accepted / draft_n per row. Decode rate is the row field `decode_tps`
(completion tokens over first-token-to-last-token time), prefill rate is
timings.prompt_per_second, TTFT is ttft_s.
"""
import argparse
import datetime
import json
import statistics as st


def load(path):
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def select(rows, runs=None, streams=None, exclude_primer=False):
    out = []
    for r in rows:
        if runs is not None and r.get("run") not in runs:
            continue
        if streams is not None and r.get("stream") not in streams:
            continue
        if exclude_primer and r.get("primer"):
            continue
        out.append(r)
    return out


def rng(vals, nd):
    return round(st.median(vals), nd), round(min(vals), nd), round(max(vals), nd)


def utc(epoch):
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def summarize(rows):
    m = {"rows_used": len(rows)}
    dec = [r["decode_tps"] for r in rows]
    ttft = [r["ttft_s"] for r in rows]
    pp = [r["timings"]["prompt_per_second"] for r in rows]
    acc = [r["timings"]["draft_n_accepted"] / r["timings"]["draft_n"] for r in rows]
    for name, vals, nd in (("decode_tps", dec, 2), ("ttft_s", ttft, 2), ("prefill_tps", pp, 1), ("acceptance", acc, 3)):
        md, lo, hi = rng(vals, nd)
        m[name + "_median"], m[name + "_min"], m[name + "_max"] = md, lo, hi
    m["prompt_n_median"] = st.median([r["timings"]["prompt_n"] for r in rows])
    m["cache_n_median"] = st.median([r["timings"]["cache_n"] for r in rows])
    m["predicted_n_median"] = st.median([r["timings"]["predicted_n"] for r in rows])
    m["finish_length_rows"] = sum(1 for r in rows if r.get("finish_reason") == "length")
    m["reasoning_chunks_total"] = sum(r.get("reasoning_chunks", 0) for r in rows)
    m["rows_status_ok"] = sum(1 for r in rows if r.get("status") == "ok")
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--runs")
    ap.add_argument("--streams")
    ap.add_argument("--exclude-primer", action="store_true")
    a = ap.parse_args()
    runs = [int(x) for x in a.runs.split(",")] if a.runs else None
    streams = [int(x) for x in a.streams.split(",")] if a.streams else None
    rows = select(load(a.file), runs, streams, a.exclude_primer)
    out = summarize(rows)
    out["first_request_start_utc"] = utc(min(r["start"] for r in rows))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
