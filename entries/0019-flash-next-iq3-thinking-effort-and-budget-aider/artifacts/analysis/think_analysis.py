#!/usr/bin/env python3
"""Re-derive the request figures of entry 0019 from the published server logs and diagnosis summaries.

Usage: python3 think_analysis.py ENTRY_DIR
Reads only files inside ENTRY_DIR. Standard library only. MIT licence.

Server-log lines start with a timestamp `M.S.ms.us` (minutes since launch); in the published copies a few of them
are written `M:S.ms.us` (see the entry's Sources), and both forms are read here.
A request is a `new prompt` line; its end is the `release` line of the same task; its wall time is the difference.
Completion tokens: the `eval time = ... / N tokens` line for requests that finished, otherwise the slot's
`n_tokens` at release minus the prompt tokens (tokens generated before the cancel). The aider window is every request whose
`new prompt` line comes after the line number in the run's aider_start_line.txt (the server-log length when aider
started); the M2 log has no such file and every request after its last timed cell is counted (see below).
"""
import json
import os
import re
import statistics
import sys

TS = re.compile(r"^(\d+)[.:](\d+)\.(\d+)\.(\d+) ")
NEW = re.compile(r"task (\d+) \| new prompt, .*task\.n_tokens = (\d+)")
REL = re.compile(r"release: id +\d+ \| task (\d+) \| stop processing: n_tokens = (\d+), truncated = (\d)")
EVAL = re.compile(r"task (\d+) \|\s+eval time =\s+[\d.]+ ms /\s+(\d+) tokens")
NGEN = re.compile(r"task (\d+) \| n_gen =\s+(\d+), tg =\s+[\d.]+ t/s, tg_3s =\s+([\d.]+) t/s")
CANCEL = re.compile(r"stop: cancel task, id_task = (\d+)")
BUDGET = "budget exhausted, forcing end sequence"
NATURAL = "deactivated (natural end)"


def secs(m):
    a, b, c, d = (int(x) for x in m.groups())
    return a * 60 + b + c / 1e3 + d / 1e6


def parse(path, start_line):
    req, ngen_last, cancels, budget, natural, tg3, cancel_t = {}, {}, set(), [], 0, [], {}
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        m = TS.match(line)
        if not m:
            continue
        t = secs(m)
        x = NEW.search(line)
        if x:
            req[int(x.group(1))] = {"line": n, "start": t, "prompt": int(x.group(2)), "end": None, "tokens": None,
                                    "truncated": None}
            continue
        x = NGEN.search(line)
        if x:
            tid = int(x.group(1))
            ngen_last[tid] = int(x.group(2))
            if n > start_line:
                tg3.append(float(x.group(3)))
            continue
        x = EVAL.search(line)
        if x and int(x.group(1)) in req:
            req[int(x.group(1))]["tokens"] = int(x.group(2))
            continue
        x = REL.search(line)
        if x and int(x.group(1)) in req:
            r = req[int(x.group(1))]
            r["end"], r["truncated"], r["rel_n"] = t, int(x.group(3)), int(x.group(2))
            continue
        x = CANCEL.search(line)
        if x:
            cancels.add(int(x.group(1)))
            cancel_t[int(x.group(1))] = t
            continue
        if BUDGET in line:
            budget.append((n, t, dict(ngen_last)))
        elif NATURAL in line and n > start_line:
            natural += 1
    for tid, r in req.items():
        r["cancelled"] = tid in cancels
        r["cancel_t"] = cancel_t.get(tid)
        if r["tokens"] is None and r.get("rel_n") is not None:
            r["tokens"] = r["rel_n"] - r["prompt"]  # slot tokens at release minus the prompt: generated before the cancel
        r["wall"] = None if r["end"] is None else round(r["end"] - r["start"], 1)
    return req, budget, natural, tg3


def pct(v, q):
    v = sorted(v)
    k = (len(v) - 1) * q
    f = int(k)
    return v[f] if f + 1 >= len(v) else v[f] + (v[f + 1] - v[f]) * (k - f)


def summarise(name, path, start_line, stop_offset=None):
    req, budget, natural, tg3 = parse(path, start_line)
    win = {k: r for k, r in req.items() if r["line"] > start_line}
    done = [r for r in win.values() if not r["cancelled"]]
    canc = [r for r in win.values() if r["cancelled"]]
    toks = [r["tokens"] for r in win.values() if r["tokens"] is not None]
    walls = [r["wall"] for r in win.values() if r["wall"] is not None]
    print("== %s (aider window: requests after server-log line %d)" % (name, start_line))
    print("requests %d, finished %d, cancelled by the client %d, never released %d, truncated=1 %d"
          % (len(win), len(done), len(canc), sum(r["end"] is None for r in win.values()),
             sum(r["truncated"] == 1 for r in win.values())))
    if stop_offset is not None:
        late = [r for r in canc if r["cancel_t"] >= stop_offset]
        print("of the cancelled: %d cancelled at or after the operator's stop decision (%.1f s after launch), %d before it;"
              " walls of those before it %.1f to %.1f s, tokens at cancel %d to %d"
              % (len(late), stop_offset, len(canc) - len(late),
                 min(r["wall"] for r in canc if r not in late), max(r["wall"] for r in canc if r not in late),
                 min(r["tokens"] for r in canc if r not in late), max(r["tokens"] for r in canc if r not in late)))
    if toks:
        print("completion tokens (all, at cancel for cancelled): min %d median %s p90 %.0f max %d sum %d; over 9000: %d"
              % (min(toks), statistics.median(toks), pct(toks, 0.9), max(toks), sum(toks), sum(t > 9000 for t in toks)))
    dt = [r["tokens"] for r in done if r["tokens"] is not None]
    if dt:
        print("completion tokens, finished only: min %d median %s p90 %.0f max %d" % (min(dt), statistics.median(dt), pct(dt, 0.9), max(dt)))
    if walls:
        print("wall s: min %.1f median %.1f max %.1f; over 540 s: %d; over 600 s: %d"
              % (min(walls), statistics.median(walls), max(walls), sum(w > 540 for w in walls), sum(w > 600 for w in walls)))
    if tg3:
        print("per-stream decode, tg_3s progress lines in the window: median %.2f t/s (%d lines)" % (statistics.median(tg3), len(tg3)))
    if canc:
        groups = {}
        if stop_offset is not None:
            print("(grouping below: only the cancellations before the operator's stop decision)")
        for r in canc:
            if stop_offset is not None and r["cancel_t"] >= stop_offset:
                continue
            groups.setdefault(r["prompt"], []).append(r)
        print("cancelled requests by prompt tokens:")
        for p, rs in sorted(groups.items(), key=lambda kv: -len(kv[1])):
            print("  prompt %d tokens: %d cancelled, wall %.1f to %.1f s, tokens at cancel %d to %d"
                  % (p, len(rs), min(r["wall"] for r in rs), max(r["wall"] for r in rs),
                     min(r["tokens"] for r in rs), max(r["tokens"] for r in rs)))
    print("reasoning ended by itself (natural end lines in the window): %d" % natural)
    inwin = [b for b in budget if b[0] > start_line]
    print("thinking cap reached (budget exhausted lines): %d in the log, %d in the aider window" % (len(budget), len(inwin)))
    for n, t, last in budget:
        # the capped task: the active task whose last progress line before the cap is highest but not above 4096
        active = [k for k, r in req.items() if r["start"] <= t and (r["end"] is None or r["end"] >= t)]
        cand = [(last.get(k, 0), k) for k in active if last.get(k, 0) <= 4096]
        g, k = max(cand) if cand else (None, None)
        r = req.get(k, {})
        print("  line %d: task %s (n_gen %s at its last progress line before the cap), prompt %s tokens, completion %s tokens"
              " (%s after 4096), wall %s s, %s"
              % (n, k, g, r.get("prompt"), r.get("tokens"), None if r.get("tokens") is None else r["tokens"] - 4096,
                 r.get("wall"), "aider window" if n > start_line else "before aider"))
    print()


def diag(entry):
    base = os.path.join(entry, "artifacts", "diag", "runs")
    print("== diagnosis runs (summary.json)")
    print("batch/prompt | body fields | reasoning chunks | completion tokens | thinking ended and answered | finish | early stop | wall s")
    rows = []
    for b in sorted(os.listdir(base)):
        bp = os.path.join(base, b)
        if not os.path.isdir(bp):
            continue
        for p in sorted(os.listdir(bp)):
            s = json.load(open(os.path.join(bp, p, "summary.json")))
            u = s.get("usage") or {}
            rows.append((b, s))
            print("%s/%s | %s | %s | %s | %s | %s | %s | %s" % (b, p, json.dumps(s["body_extra"], sort_keys=True),
                  s["reasoning_chunks"], u.get("completion_tokens"), s["thinking_ended_and_answer"], s["finish_reason"],
                  s["early_stop"], s["wall_s"]))
    for label, keep in [("effort not set (template default xhigh)", lambda s: "chat_template_kwargs" not in s["body_extra"]),
                        ("effort medium", lambda s: s["body_extra"].get("chat_template_kwargs", {}).get("reasoning_effort") == "medium"),
                        ("effort low", lambda s: s["body_extra"].get("chat_template_kwargs", {}).get("reasoning_effort") == "low")]:
        sel = [s for b, s in rows if keep(s)]
        ok = [s for s in sel if s["thinking_ended_and_answer"]]
        ct = [s["usage"]["completion_tokens"] for s in ok if s.get("usage")]
        print("%s: %d runs, %d ended thinking and answered; %d stopped at max_tokens, %d stopped by the client's repeat"
              " detector; completion tokens of answered runs %s to %s; longest answered wall %s s"
              % (label, len(sel), len(ok), sum(s["finish_reason"] == "length" for s in sel),
                 sum(s["early_stop"] == "repeat200x5" for s in sel), min(ct) if ct else None, max(ct) if ct else None,
                 max((s["wall_s"] for s in ok), default=None)))
    print()


def main():
    entry = sys.argv[1]
    for name, run in [("R1", "2026-11-30-runR1-iq3-aider-reasoning"), ("R2", "2026-12-01-runR2-iq3-aider-think-medium"),
                      ("R3", "2026-12-01-runR3-iq3-aider-think-medium-budget4096")]:
        a = os.path.join(entry, "runs", run, "artifacts")
        start = int(open(os.path.join(a, "aider_start_line.txt")).read().split()[0])
        stop = None
        if os.path.isfile(os.path.join(a, "stop_decision.time")):  # R1 only: the operator stopped the run
            import datetime
            sd = open(os.path.join(a, "stop_decision.time")).read().strip()
            sd = datetime.datetime.strptime(sd, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc).timestamp()
            stop = sd - float(open(os.path.join(a, "launch_epoch.txt")).read().split()[0])
        summarise(name, os.path.join(a, "server.log"), start, stop)
    m2 = os.path.join(entry, "artifacts", "m2-reference")
    start = int(open(os.path.join(m2, "aider_start_line.txt")).read().split()[0])
    summarise("M2 (entry 0016, thinking off)", os.path.join(m2, "server.log"), start)
    outcomes(entry)
    diag(entry)


def results(folder):
    """{language/exercise: (passed on try 1, passed within 2 tries)} from per-exercise .aider.results.json files."""
    out = {}
    for lang in sorted(os.listdir(folder)):
        for f in sorted(os.listdir(os.path.join(folder, lang))):
            r = json.load(open(os.path.join(folder, lang, f)))
            t = r.get("tests_outcomes") or []
            out[lang + "/" + f.replace(".aider.results.json", "")] = (bool(t[:1]) and t[0] is True, any(x is True for x in t))
    return out


def outcomes(entry):
    print("== per-exercise outcomes (.aider.results.json, tests_outcomes)")
    runs = {"M2": os.path.join(entry, "artifacts", "m2-reference", "aider-results"),
            "R1": os.path.join(entry, "runs", "2026-11-30-runR1-iq3-aider-reasoning", "artifacts", "aider-results"),
            "R2": os.path.join(entry, "runs", "2026-12-01-runR2-iq3-aider-think-medium", "artifacts", "aider-results"),
            "R3": os.path.join(entry, "runs", "2026-12-01-runR3-iq3-aider-think-medium-budget4096", "artifacts", "aider-results")}
    res = {k: results(v) for k, v in runs.items()}
    for k, r in res.items():
        print("%s: %d exercises with a results file, %d passed within two tries, %d on the first try"
              % (k, len(r), sum(v[1] for v in r.values()), sum(v[0] for v in r.values())))
    for a, b in [("M2", "R2"), ("M2", "R3"), ("R2", "R3")]:
        common = sorted(set(res[a]) & set(res[b]))
        ab = [e for e in common if res[a][e][1] and not res[b][e][1]]
        ba = [e for e in common if res[b][e][1] and not res[a][e][1]]
        f1 = sum(res[a][e][0] != res[b][e][0] for e in common)
        print("%s vs %s on %d common exercises: passed only in %s %d %s; passed only in %s %d %s; differ in %d;"
              " first-try outcome differs in %d" % (a, b, len(common), a, len(ab), ab, b, len(ba), ba, len(ab) + len(ba), f1))
    for k in ("M2", "R2", "R3"):
        print("%s failed within two tries: %s" % (k, sorted(e for e, v in res[k].items() if not v[1])))
    print()


if __name__ == "__main__":
    main()
