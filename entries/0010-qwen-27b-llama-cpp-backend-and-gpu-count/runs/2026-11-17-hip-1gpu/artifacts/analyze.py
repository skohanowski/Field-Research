#!/usr/bin/env python3
"""Recompute the figures of a run from its raw client rows.

    python3 analyze.py RUN_ARTIFACTS_DIR     (the folder holding cells/<cell>/bench.jsonl)

Definitions (client rows are bench_conc.py output, one JSON object per stream):
  first token       ttft_s of the row (request start to first streamed content token)
  decode t/s        completion_tokens / (stream end - first content token), per stream (equals the row's decode_tps)
  aggregate t/s     four-stream cells: sum of completion_tokens of the 4 streams of one call,
                    divided by (latest stream end - earliest stream start) of that call; median over the calls
  cache_n           tokens of the prompt served from the cache (llama.cpp cache_n; vLLM usage cached_tokens)
  prompt_tokens     tokens in the prompt as the server counted them (usage); prompt_n_processed is llama.cpp's count of
                    prompt tokens it evaluated (absent for vLLM)
  measured rows     status 'ok'; in the warm cells the primer (seed 0) is excluded
  max chunk gap     longest time between two consecutive streamed chunks of one row (chunks, not tokens)
Python 3 standard library only.
"""
import json, os, statistics as st, sys

CELLS = ["single12k_cold", "single12k_warm", "single12k_exact_repeat", "x4_cold", "x4_warm", "interference_2x40k"]


def load(art, cell):
    p = os.path.join(art, "cells", cell, "bench.jsonl")
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


def gap(r):
    ts = [c[0] for c in r.get("chunk_log") or []]
    return max((b - a for a, b in zip(ts, ts[1:])), default=None)


def r2(x, n=2):
    return None if x is None else round(x, n)


def decode(r):
    return r["completion_tokens"] / (r["end"] - r["first_content_ts"])


def cell_metrics(rows, cell):
    used = [r for r in rows if r["status"] == "ok" and not (cell.endswith("warm") and r["seed"] == 0)]
    m = {"rows_used": len(used), "seeds_used": ",".join(str(s) for s in sorted({r["seed"] for r in used}))}
    t = [r["ttft_s"] for r in used]
    d = [decode(r) for r in used]
    m.update(ttft_s_median=r2(st.median(t), 3), ttft_s_min=r2(min(t), 3), ttft_s_max=r2(max(t), 3),
             decode_tps_median=r2(st.median(d)), decode_tps_min=r2(min(d)), decode_tps_max=r2(max(d)))
    cache = [(r["cache_n"] if r.get("cache_n") is not None else r.get("cached_tokens")) for r in used]
    pt = [r["prompt_tokens_usage"] for r in used]
    m.update(cache_n_median=st.median(cache), cache_n_min=min(cache), cache_n_max=max(cache),
             prompt_tokens_median=st.median(pt), prompt_tokens_min=min(pt), prompt_tokens_max=max(pt),
             completion_tokens_total=sum(r["completion_tokens"] for r in used),
             finish_length_rows=sum(1 for r in used if r["finish_reason"] == "length"),
             max_chunk_gap_s=r2(max(gap(r) or 0 for r in used), 3))
    pn = [r["prompt_n"] for r in used if r.get("prompt_n") is not None]
    if pn:
        m.update(prompt_n_processed_median=st.median(pn), prompt_n_processed_min=min(pn), prompt_n_processed_max=max(pn))
    dn = [r.get("draft_n") for r in used if r.get("draft_n") is not None]
    if dn:
        m["draft_n_total"] = sum(dn)
        m["draft_accepted_total"] = sum(r["draft_n_accepted"] for r in used if r.get("draft_n_accepted") is not None)
    if cell.startswith("x4"):
        agg = {}
        for s in sorted({r["seed"] for r in used}):
            g = [r for r in used if r["seed"] == s]
            assert len(g) == 4, (cell, s, len(g))
            wall = max(r["end"] for r in g) - min(r["start"] for r in g)
            agg[str(s)] = {"tokens": sum(r["completion_tokens"] for r in g), "wall_s": r2(wall), "aggregate_tps": r2(sum(r["completion_tokens"] for r in g) / wall)}
        m["aggregate_tps_median"] = r2(st.median(v["aggregate_tps"] for v in agg.values()))
        m["aggregate_by_seed"] = agg
    return m


def interference(rows):
    out = []
    for s in sorted({r["seed"] for r in rows}):
        a = [r for r in rows if r["seed"] == s and r["stream"] == 0][0]
        b = [r for r in rows if r["seed"] == s and r["stream"] == 1][0]
        out.append({"seed": s, "status": [a["status"], b["status"]],
                    "stream0_decode_tps_during_second_prefill": r2(a["overlap_decode_tps"], 3),
                    "second_prefill_window_s": r2(a["window_s"], 1),
                    "stream0_decode_tps_first_token_to_end": r2(decode(a)),
                    "stream0_completion_tokens": a["completion_tokens"],
                    "stream0_max_chunk_gap_s": r2(gap(a), 2),
                    "stream1_first_token_s": r2(b["ttft_s"], 1),
                    "stream1_decode_tps": r2(decode(b)),
                    "prompt_tokens": [a["prompt_tokens_usage"], b["prompt_tokens_usage"]]})
    return out


def main(art):
    res = {}
    for c in CELLS:
        rows = load(art, c)
        if rows:
            res[c] = interference(rows) if c == "interference_2x40k" else cell_metrics(rows, c)
    return res


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1]), indent=1))
