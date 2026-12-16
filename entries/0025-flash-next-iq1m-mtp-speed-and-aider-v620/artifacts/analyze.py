#!/usr/bin/env python3
"""analyze.py ENTRY_DIR [--json]

Recomputes the speed and aider figures of entry 0025 from the published run files. Read-only; standard library only.
Run it as: python3 -I analyze.py <path to this entry's folder>

Speed (runs/*-rerun-*-speed, runs/*-first-night-*-speed-cut), from artifacts/cells/<cell>/bench.jsonl:
  rows used: status ok. Cold cells: every row (asserted: cached_tokens == 0). Warm cells: rows with seed != 0 AND cached_tokens > 0
  (asserted: these two selections are the same set, and every seed 0 row has cached_tokens == 0, i.e. the primer call). The row field
  `primer` is NOT used: in the published rows it is true on stream 0 of every call of the warm cells (every seed, so every row of
  single12k_warm and stream 0 of every x4_warm call, not only the seed 0 call) and false in the cold cells and interference_2x40k.
  decode_tps_median     median over the rows used of decode_tps (per stream: completion tokens / (end of request - first token time)).
  out_tps_over_wall     median over the batches (client calls, one per seed) of run_agg_tps (completion tokens of the call / wall time of the call,
                        prefill included).
  batch_wall_s          median over the batches of run_wall_s (seconds from launching the streams of a call to the last one finishing).
  ttft_median_s         median over the rows used of ttft_s (seconds from the request start to the first content or reasoning chunk).
  draft_acceptance      sum(draft_n_accepted) / sum(draft_n) over the rows used (server timings); None when nothing was drafted.
  batches               number of client calls used.
Aider (runs/*aider*), from artifacts/stage/wire_requests.jsonl, artifacts/aider-results.jsonl and artifacts/exercise-results.tsv:
  finished              exercises with a .aider.results.json (aider's test_cases); started = a chat history exists.
  passed_2 / passed_1   last / first entry of tests_outcomes is true.
  timeouts / attempts   wire rows with an exception (all ReadTimeout) over all wire rows (one row per HTTP attempt).
  seconds_per_exercise  mean of per-exercise `duration` over the finished exercises (aider runs 4 exercises at once, so this is latency, not wall / n).
  completion_tokens_wire  sum of completion_tokens over HTTP 200 wire rows; draft acceptance from the same rows.
"""
import glob, json, os, statistics, sys


def rows(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def med(v):
    return statistics.median(v) if v else None


def speed_cell(run, cell):
    p = "%s/artifacts/cells/%s/bench.jsonl" % (run, cell)
    if not os.path.isfile(p):
        return None
    rs = [r for r in rows(p) if r.get("status") == "ok"]
    if cell.endswith("_warm"):
        sel = [r for r in rs if r["seed"] != 0 and r.get("cached_tokens", 0) > 0]
        assert sel == [r for r in rs if r["seed"] != 0], "cache counts and seed disagree"
        assert all(r.get("cached_tokens") == 0 for r in rs if r["seed"] == 0), "seed 0 call is not cold"
    else:
        sel = rs
        if cell != "interference_2x40k":
            assert all(r.get("cached_tokens") == 0 for r in sel), "cold row with cached tokens"
    batches = {}
    for r in sel:
        batches.setdefault(r["seed"], r)
    d = sum(r.get("draft_n") or 0 for r in sel)
    a = sum(r.get("draft_n_accepted") or 0 for r in sel)
    return {"rows": len(sel), "batches": len(batches),
            "decode_tps_median": round(med([r["decode_tps"] for r in sel]), 2),
            "decode_tps_min": round(min(r["decode_tps"] for r in sel), 2), "decode_tps_max": round(max(r["decode_tps"] for r in sel), 2),
            "out_tps_over_wall_median": round(med([r["run_agg_tps"] for r in batches.values()]), 2),
            "batch_wall_s_median": round(med([r["run_wall_s"] for r in batches.values()]), 1),
            "ttft_median_s": round(med([r["ttft_s"] for r in sel]), 2),
            "completion_tokens_total": sum(r["completion_tokens"] for r in sel),
            "draft_n": d, "draft_accepted": a, "draft_acceptance": round(a / d, 4) if d else None}


def aider_arm(run):
    st = "%s/artifacts/stage" % run
    w = rows(st + "/wire_requests.jsonl")
    ex = [r for r in w if r.get("exception")]
    ok = [r for r in w if r.get("status_code") == 200]
    res = [json.loads(l)["result"] for l in open(run + "/artifacts/aider-results.jsonl") if l.strip()]
    tsv = [l.rstrip("\n").split("\t") for l in open(run + "/artifacts/exercise-results.tsv")][1:]
    d = sum(r.get("draft_n") or 0 for r in ok)
    a = sum(r.get("draft_n_accepted") or 0 for r in ok)
    kinds = sorted({r["exception"] for r in ex})
    return {"attempts": len(w), "timeouts": len(ex), "timeout_kinds": kinds, "http_200": len(ok),
            "timeout_elapsed_s_min": min((r["elapsed_s"] for r in ex), default=None), "timeout_elapsed_s_max": max((r["elapsed_s"] for r in ex), default=None),
            "started": sum(int(t[2]) for t in tsv), "finished": len(res),
            "passed_1": sum(1 for r in res if r["tests_outcomes"] and r["tests_outcomes"][0]),
            "passed_2": sum(1 for r in res if r["tests_outcomes"] and r["tests_outcomes"][-1]),
            "error_outputs": sum(r.get("num_error_outputs", 0) for r in res),
            "malformed_responses": sum(r.get("num_malformed_responses", 0) for r in res),
            "exhausted_context_windows": sum(r.get("num_exhausted_context_windows", 0) for r in res),
            "litellm_timeout_notices_finished": sum(int(t[9]) for t in tsv if t[3] == "1"),
            "litellm_timeout_notices_unfinished": sum(int(t[9]) for t in tsv if t[3] == "0"),
            "seconds_per_exercise": round(sum(r["duration"] for r in res) / len(res), 1),
            "aider_completion_tokens": sum(r["completion_tokens"] for r in res),
            "completion_tokens_wire": sum(r["completion_tokens"] for r in ok),
            "draft_n": d, "draft_accepted": a, "draft_acceptance": round(a / d, 4) if d else None}


def main(argv):
    e = argv[0]
    out = {}
    for run in sorted(glob.glob(e + "/runs/*")):
        n = os.path.basename(run)
        if os.path.isdir(run + "/artifacts/cells"):
            out[n] = {c: speed_cell(run, c) for c in ("single12k_cold", "single12k_warm", "x4_cold", "x4_warm", "interference_2x40k")}
        elif os.path.isfile(run + "/artifacts/aider-results.jsonl"):
            out[n] = aider_arm(run)
    if "--json" in argv:
        print(json.dumps(out, indent=1))
        return 0
    for n, v in out.items():
        print("==", n)
        for k, x in v.items():
            print("  ", k, x)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
