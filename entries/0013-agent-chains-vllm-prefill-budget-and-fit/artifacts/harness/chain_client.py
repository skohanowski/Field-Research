#!/usr/bin/env python3
"""chain_client.py -- agentic-chain replay for the 2026-11-19 contention night (run P1; PLAN.md section 3).

Self-contained (stdlib only). Replays K synthetic multi-turn "agent" chains on K concurrent streams against ONE llama-server
(/v1/chat/completions, streaming) and records, per turn: time to first token, prefill tokens (timings.prompt_n), cached tokens
(timings.cache_n), completion tokens, decode rate, and, for every OTHER chain that was decoding while this turn prefilled, that
neighbour's decode rate and LONGEST inter-token gap inside the overlap window ("neighbours" in the row). One row per turn.

Chains are synthetic and deterministic: the plan (turn count, tool-result sizes, reply caps, which chain/turn is the compaction and
which carries the large tool result) and every text block are functions of --seed only (hash-seeded random.random() streams; word lists and
line templates are in this file; nothing is read from any transcript or file). The assistant text echoed back into the history is what the
server really generated (as a real agent harness does), so the prompts of later turns depend on the replies; sizes in the plan are targets
(tool results are sized with the calibrated tokens-per-char of the server's own /tokenize), reply sizes are max_tokens caps.

Chain shape (PROFILE; derivation and citations: PLAN.md section 3):
  K=4 chains (= the 4 slots of the control launch), each pinned to its own slot with "id_slot" so a chain never evicts another chain's cache and
  every cache miss is the deliberate one; chain k+1 starts when chain k receives the first content token of its turn 1 (event-triggered stagger,
  as the interference cell does), so turn-1 cold prefills of chains 1..3 overlap with decoding neighbours.
  12 turns per chain; turn 1 = system+tools block 12000 tokens + task 4000 tokens (first request 16000 tokens, cold: the first line carries a per-chain nonce);
  turn t>=2 appends one tool-result message drawn from the local tool-result quantiles (median 450, p75 1340, p90 3220, p99 7100 tokens, max 14000);
  reply cap drawn from the local output-token quantiles (median 474, p75 939, p90 2084) capped at 1200;
  exactly --compactions (1) turn per seed is a simulated compaction: the first line of the prompt is rewritten (REV 2), the history is replaced by a
  3000-token summary, so the whole prompt is re-prefilled (cache miss); exactly --large-results (1) turn per seed, in another chain, carries a large
  tool result (8000 tokens). Planned context never exceeds --ceiling-tokens (44000; the slot holds 49152): tool results are scaled down at plan time when needed.

Row validity (status 'ok', else the status string says why): HTTP stream finished (finish_reason seen, no error), a non-empty reply, server completion
token count > 0, a numeric time to first token, and timings.prompt_n and timings.cache_n numeric. Whether the cache WAS used is a measurement (cache_n), not a validity rule.
A chain whose turn fails stops (its later turns cannot be built); the missing rows make the seed invalid.
Exit: 0 every planned row present and ok; 5 some row not ok or missing (rows written anyway); 2 usage / plan error; 3 tokenizer calibration failed (fail closed, no silent fallback).
"""
import argparse, hashlib, json, math, os, random, statistics, sys, threading, time, urllib.request

PROFILE = {
    "chains": 4, "turns": 12, "system_tokens": 12000, "task_tokens": 4000, "summary_tokens": 3000, "large_tokens": 8000,
    "ceiling_tokens": 44000, "reply_cap_max": 1200, "compactions": 1, "large_results": 1, "turn_overhead_tokens": 60,
}
# piecewise log-linear quantile tables: (cumulative probability, tokens). Source: the local transcript profile (research input, PLAN.md section 3).
TOOL_Q = [(0.0, 20), (0.25, 100), (0.5, 450), (0.75, 1340), (0.9, 3220), (0.99, 7100), (1.0, 14000)]
REPLY_Q = [(0.0, 40), (0.25, 273), (0.5, 474), (0.75, 939), (0.9, 2084), (0.99, 7588), (1.0, 32600)]
TOOLS = ["shell", "read_file", "grep", "list_dir", "run_tests", "git_diff", "edit_file", "search_symbols"]
WORDS = ("alpha beta gamma delta epsilon zeta theta kappa lambda sigma omega buffer cursor handler router queue worker session token cache index "
         "parser writer reader scheduler dispatcher registry resolver loader mapper filter sorter merger splitter encoder decoder client server "
         "request response payload header status retry timeout backoff config option flag value result error warning record batch window shard "
         "region cluster node leader follower commit rollback snapshot journal segment offset length bucket digest checksum signal event stream").split()
KW = ["def", "class", "fn", "func", "async def", "struct", "impl", "interface"]
LEVELS = ["INFO", "DEBUG", "WARN", "ERROR", "TRACE"]
EXTS = ["py", "rs", "go", "ts", "c", "toml", "json", "md"]


class PlanError(Exception):
    pass


class Rng:
    """hash-seeded stream; only random.Random.random() is used (stable across Python versions)."""
    def __init__(self, *parts):
        h = hashlib.sha256(":".join(str(p) for p in parts).encode()).hexdigest()
        self.r = random.Random(int(h[:16], 16))

    def u(self):
        return self.r.random()

    def pick(self, seq):
        return seq[int(self.u() * len(seq)) % len(seq)]

    def below(self, n):
        return int(self.u() * n) % n


def qfn(Q, u):
    u = min(max(u, 0.0), 1.0)
    for (a, x), (b, y) in zip(Q, Q[1:]):
        if u <= b:
            f = (u - a) / (b - a) if b > a else 0.0
            return math.exp(math.log(x) + f * (math.log(y) - math.log(x)))
    return float(Q[-1][1])


def gen_text(rng, nchars):
    """code/log-like synthetic text of exactly nchars characters (whole lines, then cut)."""
    out, n = [], 0
    while n < nchars:
        k = rng.below(5)
        ident = "%s_%s_%d" % (rng.pick(WORDS), rng.pick(WORDS), rng.below(97))
        if k == 0:
            line = "src/%s/%s.%s:%d: %s %s(%s, %s) -> %s" % (rng.pick(WORDS), rng.pick(WORDS), rng.pick(EXTS), 1 + rng.below(900), rng.pick(KW), ident, rng.pick(WORDS), rng.pick(WORDS), rng.pick(WORDS))
        elif k == 1:
            line = "[2026-11-%02dT%02d:%02d:%02dZ] %s %s.%s: %s %s %d %s" % (1 + rng.below(28), rng.below(24), rng.below(60), rng.below(60), rng.pick(LEVELS), rng.pick(WORDS), ident, rng.pick(WORDS), rng.pick(WORDS), rng.below(100000), rng.pick(WORDS))
        elif k == 2:
            line = "    %s = %s.%s(%d, %d, %s)" % (ident, rng.pick(WORDS), rng.pick(WORDS), rng.below(5000), rng.below(5000), rng.pick(WORDS))
        elif k == 3:
            line = "%s %s %s %s %s %s %s %d" % tuple([rng.pick(WORDS) for _ in range(7)] + [rng.below(1000)])
        else:
            line = "%s %s: expected %d got %d (%s)" % (rng.pick(["assert", "check", "verify"]), ident, rng.below(1000), rng.below(1000), rng.pick(WORDS))
        out.append(line); n += len(line) + 1
    return "\n".join(out)[:nchars]


def make_plan(seed, chains, turns, ceiling, system_tokens=None, task_tokens=None, summary_tokens=None, large_tokens=None,
              reply_cap_max=None, compactions=None, large_results=None, overhead=None):
    P = dict(PROFILE)
    for k, v in (("system_tokens", system_tokens), ("task_tokens", task_tokens), ("summary_tokens", summary_tokens), ("large_tokens", large_tokens),
                 ("reply_cap_max", reply_cap_max), ("compactions", compactions), ("large_results", large_results), ("turn_overhead_tokens", overhead)):
        if v is not None:
            P[k] = v
    P["chains"], P["turns"], P["ceiling_tokens"] = chains, turns, ceiling
    base = P["system_tokens"] + P["task_tokens"]
    if chains < 2 or turns < 2:
        raise PlanError("need at least 2 chains and 2 turns")
    if (P["compactions"] > 0 or P["large_results"] > 0) and turns < 7:
        raise PlanError("a compaction / large result needs at least 7 turns")
    pr = Rng(seed, "plan")
    # which (chain, turn) pairs are the compactions and the large results: different chains, deterministic
    order = list(range(chains))
    for i in range(chains - 1, 0, -1):
        j = pr.below(i + 1); order[i], order[j] = order[j], order[i]
    comp = {}; large = {}
    for i in range(P["compactions"]):
        comp[order[i % chains]] = 6 + pr.below(max(1, min(4, turns - 5)))               # turn 6..9 of 12 (1-based): late enough for a long history to be dropped
    for i in range(P["large_results"]):
        c = order[(P["compactions"] + i) % chains]
        large[c] = 4 + pr.below(max(1, min(5, turns - 4)))                                 # turn 4..8
    if set(comp) & set(large):
        raise PlanError("compaction and large result must be in different chains (too few chains for the request)")
    plan = []
    ov = P["turn_overhead_tokens"]
    for c in range(chains):
        r = Rng(seed, "chain", c)
        draws = [qfn(TOOL_Q, r.u()) for _ in range(turns - 1)]                  # draws[t-2] = tool-result size delivered at turn t (t >= 2)
        caps = [min(int(qfn(REPLY_Q, r.u())), P["reply_cap_max"]) for _ in range(turns)]   # caps[t-1] = reply cap of turn t
        f = 1.0
        while True:
            tool = {t: (P["large_tokens"] if large.get(c) == t else max(20, int(round(draws[t - 2] * f)))) for t in range(2, turns + 1)}
            ctxs, worst, cur = [], 0, 0
            for t in range(1, turns + 1):
                if t == 1:
                    cur = base + ov
                elif comp.get(c) == t:
                    cur = base + P["summary_tokens"] + tool[t] + 2 * ov              # history replaced by the summary
                else:
                    cur = cur + caps[t - 2] + tool[t] + ov                           # worst case: the previous reply used its whole cap
                ctxs.append(cur); worst = max(worst, cur + caps[t - 1])
            if worst <= ceiling:
                break
            f *= 0.9
            if f < 0.05:
                raise PlanError("chain %d cannot be planned under the context ceiling %d (worst %d)" % (c, ceiling, worst))
        rows = []
        for t in range(1, turns + 1):
            kind = "cold_first" if t == 1 else ("cache_miss_compaction" if comp.get(c) == t else "cached_delta")
            rows.append({"chain": c, "turn": t, "kind": kind, "large_result": large.get(c) == t, "tool_tokens": tool[t] if t > 1 else 0,
                         "reply_cap": caps[t - 1], "ctx_planned": ctxs[t - 1], "tool": TOOLS[int(Rng(seed, "tool", c, t).u() * len(TOOLS)) % len(TOOLS)]})
        plan.append({"chain": c, "scale": round(f, 3), "rows": rows})
    return {"seed": seed, "profile": P, "compaction": comp, "large": large, "chains": plan}


def plan_hash(plan):
    return hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()[:16]


def build_messages(seed, c, t, plan_chain, tpc, P):
    """messages for turn t of chain c. hist = list of (role, text) kept by the caller (reset by a compaction)."""
    spec = plan_chain["rows"][t - 1]
    def chars(n): return int(round(n / tpc))
    if t == 1:
        sysm = "SESSION %s REV 1\n%s" % (hashlib.sha256(("%s:%s" % (seed, c)).encode()).hexdigest()[:16], gen_text(Rng(seed, "sys", c), chars(P["system_tokens"])))
        task = "TASK %d-%d\n%s" % (seed, c, gen_text(Rng(seed, "task", c), chars(P["task_tokens"])))
        return [("system", sysm), ("user", task)]
    words = max(20, int(spec["reply_cap"] * 0.6))
    tool = "[tool result %d: %s]\n%s\n\n---\nContinue. In about %d words, state what this shows and the next step." % (
        t - 1, spec["tool"], gen_text(Rng(seed, "tool", c, t), chars(spec["tool_tokens"])), words)
    if spec["kind"] == "cache_miss_compaction":
        sysm = "SESSION %s REV 2\n%s" % (hashlib.sha256(("%s:%s" % (seed, c)).encode()).hexdigest()[:16], gen_text(Rng(seed, "sys", c), chars(P["system_tokens"])))
        task = "TASK %d-%d\n%s" % (seed, c, gen_text(Rng(seed, "task", c), chars(P["task_tokens"])))
        summ = "[earlier work was compacted; summary of turns 1-%d follows]\n%s" % (t - 1, gen_text(Rng(seed, "summary", c, t), chars(P["summary_tokens"])))
        return [("system", sysm), ("user", task), ("user", summ), ("user", tool)]
    return [("user", tool)]


# ------------------------------------------------------------------ measurement

def cum_at(log, t, scale):
    c = 0
    for ts, cum in log:
        if ts <= t:
            c = cum
        else:
            break
    return c * scale


def longest_gap(log, w0, w1):
    """longest time between consecutive content chunks inside [w0, w1], the window edges counting as events (a window with no chunk at all is one gap of w1-w0)."""
    ts = [w0] + [t for t, _ in log if w0 < t <= w1] + [w1]
    return max(b - a for a, b in zip(ts, ts[1:]))


def neighbour_windows(rows, min_window_s=1.0):
    """annotate every row R with the other chains' decode behaviour while R prefilled. R prefill interval = [start, first content token];
    neighbour N decode interval = [N first content token, N last content token]. Entries only for windows >= min_window_s."""
    for R in rows:
        R["nb"] = []; R["nb_n"] = 0; R["nb_min_tps"] = None; R["nb_max_gap_s"] = None; R["nb_window_s"] = None
        if not R.get("start") or not R.get("first_content_ts"):
            continue
        p0, p1 = R["start"], R["first_content_ts"]
        for N in rows:
            if N is R or N["chain"] == R["chain"] or N.get("status") != "ok" or not N.get("first_content_ts") or not N.get("last_content_ts"):
                continue
            w0, w1 = max(p0, N["first_content_ts"]), min(p1, N["last_content_ts"])
            if w1 - w0 < min_window_s:
                continue
            scale = N.get("tokens_per_chunk") or 1.0
            toks = cum_at(N["chunk_log"], w1, scale) - cum_at(N["chunk_log"], w0, scale)
            R["nb"].append({"chain": N["chain"], "turn": N["turn"], "window_s": w1 - w0, "tokens": toks, "tps": toks / (w1 - w0), "longest_gap_s": longest_gap(N["chunk_log"], w0, w1)})
        if R["nb"]:
            R["nb_n"] = len(R["nb"]); R["nb_min_tps"] = min(e["tps"] for e in R["nb"]); R["nb_max_gap_s"] = max(e["longest_gap_s"] for e in R["nb"]); R["nb_window_s"] = sum(e["window_s"] for e in R["nb"])


# ------------------------------------------------------------------ HTTP

def http_json(url, body, timeout=120):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def calibrate(args):
    """tokens per character of the generator's own text, from the server's /tokenize (one call); --tokens-per-char when no tokenizer is given."""
    if not args.tokenize_url:
        return args.tokens_per_char
    sample = gen_text(Rng("calibration"), 30000)
    n = len(http_json(args.tokenize_url, {"content": sample})["tokens"])
    if n <= 0:
        raise RuntimeError("tokenize returned no tokens")
    return n / len(sample)


def stream_turn(args, msgs, chain, max_tokens, on_first):
    rec = {"start": time.time()}
    body = {"messages": msgs, "stream": True, "max_tokens": max_tokens, "temperature": 0, "stream_options": {"include_usage": True},
            "id_slot": chain, "cache_prompt": True}
    if args.model:
        body["model"] = args.model
    if args.no_think:
        body["chat_template_kwargs"] = {"enable_thinking": False}
    t0 = time.monotonic(); text = []; log = []; chunks = reason = 0; first = None; first_c = None; last_c = None; finish = False
    try:
        req = urllib.request.Request(args.url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", "Accept": "text/event-stream"})
        with urllib.request.urlopen(req, timeout=args.timeout) as r:
            for raw in r:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                payload = line[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    j = json.loads(payload)
                except Exception:
                    continue
                if j.get("error"):
                    rec["error"] = str(j["error"])[:300]
                if j.get("usage"):
                    rec["usage"] = j["usage"]
                if j.get("timings"):
                    rec["timings"] = j["timings"]
                for ch in j.get("choices") or []:
                    d = ch.get("delta") or {}
                    now = time.monotonic()
                    if d.get("content"):
                        chunks += 1; text.append(d["content"]); first_c = first_c or now; first = first or now; last_c = now
                        if chunks == 1:
                            on_first.set()
                        log.append([time.time(), chunks])
                    elif d.get("reasoning_content") or d.get("reasoning"):
                        reason += 1; first = first or now
                    if ch.get("finish_reason"):
                        rec["finish_reason"] = ch["finish_reason"]; finish = True
    except Exception as e:
        rec["error"] = ("%s: %s" % (type(e).__name__, e))[:300]
    finally:
        on_first.set()
    end = time.monotonic()
    tm, us = rec.get("timings") or {}, rec.get("usage") or {}
    ct = us.get("completion_tokens") or tm.get("predicted_n")
    rec.update({"end": rec["start"] + (end - t0), "ttft_s": (first - t0) if first else None, "ttft_content_s": (first_c - t0) if first_c else None,
                "first_content_ts": (rec["start"] + (first_c - t0)) if first_c else None, "last_content_ts": (rec["start"] + (last_c - t0)) if last_c else None,
                "total_s": end - t0, "out_chunks": chunks, "reasoning_chunks": reason, "completion_tokens": ct, "chunk_log": log,
                "tokens_per_chunk": (ct / chunks) if ct and chunks else None,
                "decode_tps": (ct / (end - first)) if ct and first and end > first else None,
                "prompt_n": tm.get("prompt_n"), "cache_n": tm.get("cache_n"), "draft_n": tm.get("draft_n"), "draft_n_accepted": tm.get("draft_n_accepted"),
                "prompt_tokens_usage": us.get("prompt_tokens"), "reply_text": "".join(text)})
    def num(v): return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
    if rec.get("error"):
        rec["status"] = "error"
    elif not finish:
        rec["status"] = "truncated"
    elif not num(ct) or ct <= 0:
        rec["status"] = "no_usage"
    elif args.no_think and reason > 0:
        rec["status"] = "reasoning_leak"
    elif not rec["reply_text"].strip():
        rec["status"] = "invalid:empty_reply"
    elif not num(rec["ttft_s"]) or rec["last_content_ts"] is None:
        rec["status"] = "invalid:no_first_token"
    elif not num(rec["prompt_n"]) or not num(rec["cache_n"]):
        rec["status"] = "invalid:no_timings"
    else:
        rec["status"] = "ok"
    if rec["status"] != "ok" and not rec.get("error"):
        rec["error"] = rec["status"]
    pn = rec["prompt_n"] if num(rec["prompt_n"]) else 0
    cn = rec["cache_n"] if num(rec["cache_n"]) else 0
    rec["prompt_total"] = pn + cn if (num(rec["prompt_n"]) and num(rec["cache_n"])) else rec["prompt_tokens_usage"]
    rec["cache_frac"] = (cn / (pn + cn)) if (pn + cn) > 0 and rec["status"] == "ok" else None
    return rec


def run(args):
    plan = make_plan(args.seed, args.chains, args.turns, args.ceiling_tokens, system_tokens=args.system_tokens, task_tokens=args.task_tokens,
                     summary_tokens=args.summary_tokens, large_tokens=args.large_tokens, reply_cap_max=args.reply_cap_max,
                     compactions=args.compactions, large_results=args.large_results)
    P = plan["profile"]
    try:
        tpc = calibrate(args)
    except Exception as e:
        print("ABORT: tokenizer calibration failed (%s: %s); no fallback" % (type(e).__name__, e), file=sys.stderr); return 3
    print("seed=%d plan=%s tokens_per_char=%.4f (%s) chains=%d turns=%d compaction=%s large=%s" % (
        args.seed, plan_hash(plan), tpc, "tokenize" if args.tokenize_url else "fixed", args.chains, args.turns, plan["compaction"], plan["large"]), flush=True)
    raw = open("%s.raw.seed%d" % (args.out, args.seed), "a")
    lock = threading.Lock(); all_rows = []; events = [threading.Event() for _ in range(args.chains)]

    def chain_thread(c):
        pc = plan["chains"][c]
        if c > 0:
            events[c - 1].wait()
        hist = []
        for t in range(1, args.turns + 1):
            spec = pc["rows"][t - 1]
            new = build_messages(args.seed, c, t, pc, tpc, P)
            if spec["kind"] in ("cold_first", "cache_miss_compaction"):
                hist = list(new)
            else:
                hist = hist + new
            msgs = [{"role": r, "content": x} for r, x in hist]
            rec = stream_turn(args, msgs, c, spec["reply_cap"], events[c] if t == 1 else threading.Event())
            rec.update({"cell": "agentic_chains", "seed": args.seed, "chain": c, "turn": t, "slot": c, "kind": spec["kind"], "large_result": spec["large_result"],
                        "tool_tokens_planned": spec["tool_tokens"], "reply_cap": spec["reply_cap"], "ctx_planned": spec["ctx_planned"], "plan_hash": plan_hash(plan),
                        "tokens_per_char": tpc, "model": args.model})
            with lock:
                all_rows.append(rec)
                raw.write(json.dumps({k: v for k, v in rec.items() if k != "reply_text"}) + "\n"); raw.flush()
            print("chain %d turn %2d %-21s%s status=%s ttft=%s prompt_n=%s cache_n=%s completion=%s" % (
                c, t, spec["kind"], " LARGE" if spec["large_result"] else "", rec["status"], "n/a" if rec["ttft_s"] is None else "%.1f" % rec["ttft_s"], rec["prompt_n"], rec["cache_n"], rec["completion_tokens"]), flush=True)
            if rec["status"] != "ok":
                print("chain %d STOPS at turn %d: %s" % (c, t, rec.get("error")), flush=True)
                break
            hist.append(("assistant", rec["reply_text"]))
    t0 = time.time()
    threads = [threading.Thread(target=chain_thread, args=(c,)) for c in range(args.chains)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    raw.close()
    all_rows.sort(key=lambda r: (r["chain"], r["turn"]))
    neighbour_windows(all_rows, args.min_window_s)
    with open(args.out, "a") as out:
        for r in all_rows:
            r.pop("reply_text", None); out.write(json.dumps(r) + "\n")
    planned = args.chains * args.turns; ok = sum(1 for r in all_rows if r["status"] == "ok")
    print("wall=%.1fs rows=%d ok=%d planned=%d" % (time.time() - t0, len(all_rows), ok, planned), flush=True)
    for kind in ("cold_first", "cached_delta", "cache_miss_compaction"):
        rs = [r for r in all_rows if r["kind"] == kind and r["status"] == "ok"]
        if rs:
            tp = [r["nb_min_tps"] for r in rs if r["nb_min_tps"] is not None]; gp = [r["nb_max_gap_s"] for r in rs if r["nb_max_gap_s"] is not None]
            print("  %-22s n=%d ttft_median=%.1fs prompt_n_median=%d cache_n_median=%d | rows with decoding neighbours=%d min neighbour tps=%s max neighbour gap=%s" % (
                kind, len(rs), statistics.median(r["ttft_s"] for r in rs), statistics.median(r["prompt_n"] for r in rs), statistics.median(r["cache_n"] for r in rs),
                len(tp), "n/a" if not tp else "%.2f" % min(tp), "n/a" if not gp else "%.1fs" % max(gp)))
    if ok != planned:
        print("BENCH_FAILED: %d of %d planned rows are ok (a failed turn stops its chain; see status/error in %s)" % (ok, planned, args.out), file=sys.stderr); return 5
    return 0


def print_plan(plan):
    P = plan["profile"]
    print("profile: " + json.dumps(P, sort_keys=True))
    print("plan_hash=%s seed=%d compaction(chain->turn)=%s large_result(chain->turn)=%s" % (plan_hash(plan), plan["seed"], plan["compaction"], plan["large"]))
    for pc in plan["chains"]:
        print("chain %d (tool scale %.2f): " % (pc["chain"], pc["scale"]) + " | ".join(
            "t%d %s tool=%d cap=%d ctx=%d%s" % (r["turn"], {"cold_first": "COLD", "cached_delta": "delta", "cache_miss_compaction": "COMPACT"}[r["kind"]], r["tool_tokens"], r["reply_cap"], r["ctx_planned"], " LARGE" if r["large_result"] else "") for r in pc["rows"]))


def selftest():
    # quantile table: monotone, hits its knots
    assert abs(qfn(TOOL_Q, 0.5) - 450) < 1e-6 and abs(qfn(TOOL_Q, 0.9) - 3220) < 1e-6 and abs(qfn(TOOL_Q, 1.0) - 14000) < 1e-6
    us = [i / 200 for i in range(201)]; vs = [qfn(TOOL_Q, u) for u in us]; assert all(a <= b + 1e-9 for a, b in zip(vs, vs[1:]))
    # window fixture: neighbour decodes tokens at t=1..10 (1 token per second) except a 5 s hole 4..9; R prefills 3..8 -> window 4.0..8.0? (neighbour first token 0.5)
    log = [[1.0, 1], [2.0, 2], [3.0, 3], [4.0, 4], [9.0, 5], [10.0, 6]]
    N = {"chain": 1, "turn": 1, "status": "ok", "first_content_ts": 0.5, "last_content_ts": 10.0, "chunk_log": log, "tokens_per_chunk": 1.0}
    R = {"chain": 0, "turn": 2, "status": "ok", "start": 3.0, "first_content_ts": 9.5, "chunk_log": [], "tokens_per_chunk": 1.0}
    neighbour_windows([R, N], 1.0)
    e = R["nb"][0]; assert abs(e["window_s"] - 6.5) < 1e-9 and abs(e["tokens"] - 2.0) < 1e-9 and abs(e["longest_gap_s"] - 5.0) < 1e-9, e
    assert R["nb_max_gap_s"] == e["longest_gap_s"] and N["nb_n"] == 0
    print("SELFTEST PASS")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url"); ap.add_argument("--tokenize-url", default=None); ap.add_argument("--model", default=None)
    ap.add_argument("--tokens-per-char", type=float, default=0.27, help="used only when no --tokenize-url is given (stub tests)")
    ap.add_argument("--seed", type=int, default=0); ap.add_argument("--out", default="chain_rows.jsonl")
    ap.add_argument("--chains", type=int, default=PROFILE["chains"]); ap.add_argument("--turns", type=int, default=PROFILE["turns"])
    ap.add_argument("--system-tokens", type=int, default=None); ap.add_argument("--task-tokens", type=int, default=None)
    ap.add_argument("--summary-tokens", type=int, default=None); ap.add_argument("--large-tokens", type=int, default=None)
    ap.add_argument("--ceiling-tokens", type=int, default=PROFILE["ceiling_tokens"]); ap.add_argument("--reply-cap-max", type=int, default=None)
    ap.add_argument("--compactions", type=int, default=None); ap.add_argument("--large-results", type=int, default=None)
    ap.add_argument("--min-window-s", type=float, default=1.0, help="neighbour entries only for overlap windows at least this long")
    ap.add_argument("--no-think", action="store_true"); ap.add_argument("--timeout", type=float, default=1200)
    ap.add_argument("--dry-run", action="store_true", help="print the plan, send nothing"); ap.add_argument("--count-rows", action="store_true", help="print the number of planned rows (chains x turns) and exit")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        selftest(); return 0
    try:
        plan = make_plan(args.seed, args.chains, args.turns, args.ceiling_tokens, system_tokens=args.system_tokens, task_tokens=args.task_tokens,
                         summary_tokens=args.summary_tokens, large_tokens=args.large_tokens, reply_cap_max=args.reply_cap_max,
                         compactions=args.compactions, large_results=args.large_results)
    except PlanError as e:
        print("PLAN ERROR: %s" % e, file=sys.stderr); return 2
    if args.count_rows:
        print(args.chains * args.turns); return 0
    if args.dry_run:
        print_plan(plan); print("dry run: nothing sent"); return 0
    if not args.url:
        ap.error("--url required unless --dry-run / --count-rows / --selftest")
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
