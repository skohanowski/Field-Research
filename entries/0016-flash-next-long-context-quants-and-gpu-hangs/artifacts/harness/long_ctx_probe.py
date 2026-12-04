#!/usr/bin/env python3
"""long_ctx_probe.py -- long-context needle acceptance probe (plan section 3). Standard library only.

  long_ctx_probe.py single|shape --run-dir RUN_DIR --out-dir DIR --model ALIAS --seed N --launch-epoch E --server-log PATH --pid PID --sent-log PATH
                    [--prompt-tokens 189000] [--small-tokens 23000] [--max-tokens N] [--timeout 7200] --deadline-epoch E   (REQUIRED)
                    [--floor N] [--ceiling N] [--stagger-s 30] [--filler-git DIR] [--filler-rev REV]

single: one request of --prompt-tokens (default 189,000 +-1,000), max_tokens 256, PASS needs prompt_tokens in [185,000 .. 192,500].
shape : four concurrent requests, each with three needles of its own: two of --prompt-tokens (default 89,000) and two of --small-tokens
        (default 23,000) started --stagger-s (default 30) after the first pair; max_tokens 1,000.
shape also sends id_slot 0-3, polls GET /slots every 5 s (slots_poll.jsonl), runs one follow-up per session and evaluates the plan's capacity
criterion C1-C5 (check_c1..check_c5, result.json "capacity"). A violation is FAIL; a missing or unparseable field, failed poll or unreadable log is UNVERIFIED.
Completion accounting: sent_requests.log gets streams=4 (first turns) + 4 x streams=1 (shape follow-ups) + streams=1 (the 16-token follow-up) = 9;
/slots GETs are not completions and the server logs no 'new prompt,' line for them, which is what count_requests.sh counts.
Both talk to http://localhost:8401 only. Every prompt is sized with the server's /tokenize and checked against the target (+-1,000)
BEFORE anything is sent; expected.json (names, codes, depths, hashes) is written before sending; every request body and raw reply is saved.

Exit codes: 0 PASS, 1 FAIL, 2 usage/config error (nothing sent), 3 UNVERIFIED (client timeout, or missing/unreadable evidence).
A client timeout is UNVERIFIED-timeout and is never read as a context failure.
"""
import argparse
import datetime
import hashlib
import http.client
import json
import os
import random
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.parse

ALLOWED_BASE = "http://localhost:8401"
DEADLINE = None            # epoch seconds; set from the REQUIRED --deadline-epoch in run(); every network wait is capped by it
HERE = os.path.dirname(os.path.abspath(__file__))
SIZE_TOL = 1000            # accepted distance between the /tokenize count and the target
SEARCH_TOL = 300           # the sizing loop stops once it is this close
EXT = (".c", ".cc", ".cpp", ".h", ".hpp", ".cu", ".cuh", ".comp", ".py", ".md", ".txt", ".cmake", ".glsl")
MAX_FILE_BYTES = 1_500_000
ADJ = ["AMBER", "BRISK", "COBALT", "DUSTY", "EMBER", "FROSTED", "GILDED", "HOLLOW", "IVORY", "JADE", "KINDLY", "LUNAR", "MOSSY", "NIMBLE", "OPAL", "PEWTER"]
NOUN = ["FALCON", "HARBOR", "LANTERN", "MEADOW", "ORCHARD", "PEBBLE", "QUARRY", "RAVEN", "SPARROW", "THISTLE", "TUNDRA", "VALLEY", "WILLOW", "YARROW", "ZEPHYR", "BEACON"]
DEPTHS = (0.02, 0.50, 0.97)
BAD_SERVER_LOG = re.compile(r"DeviceLost|ErrorDeviceLost|terminate called")
PASS, FAIL, UNVERIFIED = "PASS", "FAIL", "UNVERIFIED"
EXITS = {PASS: 0, FAIL: 1, UNVERIFIED: 3}


def cap(t):
    """a timeout capped by the deadline; raises Unverified when the deadline has passed (nothing may run past 13:30 UTC)"""
    if DEADLINE is None:
        raise Abort("deadline not set")
    left = DEADLINE - time.time()
    if left <= 1:
        raise Unverified("UNVERIFIED-timeout: the deadline has passed")
    return min(t, left)


class Abort(Exception):
    """usage / configuration problem: exit 2, nothing sent"""


class Unverified(Exception):
    """evidence could not be obtained: exit 3"""


def worst(verdicts):
    if FAIL in verdicts:
        return FAIL
    if UNVERIFIED in verdicts:
        return UNVERIFIED
    return PASS


# ---------------------------------------------------------------- filler
def git(gdir, *args):
    r = subprocess.run(["git", "-C", gdir, "--no-optional-locks"] + list(args), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise Abort("git %s failed: %s" % (" ".join(args), r.stderr.decode("utf-8", "replace").strip()))
    return r.stdout


def list_filler(gdir, rev):
    full = git(gdir, "rev-parse", "--verify", rev + "^{commit}").decode().strip()
    if not full.startswith(rev.lower()):
        raise Abort("rev %s resolved to %s" % (rev, full))
    names = git(gdir, "ls-tree", "-r", "--name-only", full).decode("utf-8", "replace").split("\n")
    names = sorted(n for n in names if n and n.lower().endswith(EXT))
    if not names:
        raise Abort("no filler source files at %s" % rev)
    return full, names


def load_filler_lines(gdir, full, names, start, min_chars):
    """Source files in sorted order, rotated to begin at index `start`, as lines, until min_chars of text.
    Returns (lines, [(path, sha256)])."""
    lines, used, chars = [], [], 0
    for k in range(len(names)):
        p = names[(start + k) % len(names)]
        blob = git(gdir, "show", "%s:%s" % (full, p))
        if len(blob) > MAX_FILE_BYTES or b"\0" in blob:
            continue
        text = blob.decode("utf-8", "replace")
        used.append((p, hashlib.sha256(blob).hexdigest()))
        lines.append("=== FILE %s ===" % p)
        lines.extend(text.split("\n"))
        chars += len(text)
        if chars >= min_chars:
            return lines, used
    raise Abort("filler exhausted: %d chars of %d needed" % (chars, min_chars))


# ---------------------------------------------------------------- prompt
def make_needles(seed, filler_text):
    rng = random.Random(seed)
    low = filler_text.lower()
    for _ in range(200):
        names = ["%s-%s" % (rng.choice(ADJ), rng.choice(NOUN)) for _ in range(3)]
        codes = [str(rng.randint(10_000_000, 99_999_999)) for _ in range(3)]
        if len(set(names)) < 3 or len(set(codes)) < 3:
            continue
        if any(n.lower() in low for n in names) or any(c in filler_text for c in codes):
            continue
        return [{"name": n, "code": c, "sentence": "The access code for vault %s is %s." % (n, c), "depth": d}
                for n, c, d in zip(names, codes, DEPTHS)]
    raise Abort("could not draw needles that are absent from the filler")


def make_question(needles):
    q = ("Question: the text above states the access code of exactly three vaults: %s. "
         "Answer with only a JSON object that maps each of these vault names to its 8-digit access code, for example "
         "{\"<vault name>\": \"<code>\"}, and nothing else." % ", ".join(n["name"] for n in needles))
    for n in needles:
        if n["code"] in q or n["sentence"] in q:
            raise Abort("question text contains a needle")
    if re.search(r"\d{8}", q):
        raise Abort("question text contains an 8-digit number")
    return q


def assemble(lines, n, needles, tag, question):
    body = lines[:n]
    total = sum(len(l) + 1 for l in body)
    pos, cum, k = {}, 0, 0
    for i, l in enumerate(body):                      # depth is by characters (a line count would skew it: source lines differ in length)
        while k < len(needles) and cum >= needles[k]["depth"] * total:
            pos.setdefault(i, []).append(needles[k]); k += 1
        cum += len(l) + 1
    if k != len(needles):
        raise Abort("could not place the needles")
    out = []
    for i, line in enumerate(body):
        for nd in pos.get(i, []):
            out.append(nd["sentence"])
        out.append(line)
    pre = "Document bundle %s. Read the whole text below carefully; it contains source files and three short notes about vault access codes.\n\n" % tag
    return pre + "\n".join(out) + "\n\n" + question


def size_prompt(count_fn, lines, needles, tag, question, target, size_tol=SIZE_TOL, search_tol=SEARCH_TOL):
    """Find the number of filler lines whose assembled prompt counts target +- search_tol tokens with count_fn (the server's /tokenize).
    Returns (prompt, n_lines, tokens). Raises Abort when it does not converge or the filler is too short."""
    n = min(len(lines), 2000)
    for it in range(12):
        text = assemble(lines, n, needles, tag, question)
        c = count_fn(text)
        if abs(c - target) <= search_tol:
            break
        if c <= 0:
            raise Abort("tokenizer returned a non-positive count")
        n_new = max(100, int(n + (target - c) * n / c))
        if n_new == n:
            n_new = n + (1 if c < target else -1)
        if n_new > len(lines):
            raise Abort("filler too short: need %d lines, have %d" % (n_new, len(lines)))
        n = n_new
    else:
        raise Abort("prompt sizing did not converge to %d +-%d tokens" % (target, search_tol))
    # final verification, independent of the search loop
    text = assemble(lines, n, needles, tag, question)
    c = count_fn(text)
    if abs(c - target) > size_tol:
        raise Abort("final token count %d is not within %d of %d" % (c, size_tol, target))
    return text, n, c


def build_stream(name, target, seed, idx, count_fn, gdir, full, names, nfiles_stride, floor, ceiling, max_tokens, delay):
    """Build one stream: filler (rotated per stream so the four prompts share no prefix), needles, question, size, verify."""
    min_chars = target * 6
    lines, used = load_filler_lines(gdir, full, names, idx * nfiles_stride, min_chars)
    needles = make_needles(seed, "\n".join(lines))
    question = make_question(needles)
    tag = "%s-%s-%s" % (seed, name, hashlib.sha256(("%s/%s" % (seed, name)).encode()).hexdigest()[:8])
    return finish_stream(name, target, seed, count_fn, lines, used, needles, question, tag, floor, ceiling, max_tokens, delay)


def finish_stream(name, target, seed, count_fn, lines, used, needles, question, tag, floor, ceiling, max_tokens, delay):
    text, n, c = size_prompt(count_fn, lines, needles, tag, question, target)
    pos = {nd["name"]: text.find(nd["sentence"]) for nd in needles}
    for nd in needles:
        if text.count(nd["sentence"]) != 1 or text.count(nd["code"]) != 1:
            raise Abort("needle %s is not present exactly once in the prompt" % nd["name"])
        if text.find(question) <= pos[nd["name"]]:
            raise Abort("needle after the question")
    return {
        "name": name, "seed": seed, "target_tokens": target, "tokenized_tokens": c, "floor": floor, "ceiling": ceiling,
        "max_tokens": max_tokens, "delay_s": delay, "prompt": text, "prompt_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "prompt_chars": len(text), "filler_lines": n, "filler_files": [{"path": p, "sha256": s} for p, s in used],
        "question": question,
        "needles": [{"name": nd["name"], "code": nd["code"], "depth_planned": nd["depth"], "char_offset": pos[nd["name"]],
                     "char_depth": round(pos[nd["name"]] / len(text), 4)} for nd in needles],
    }


# ---------------------------------------------------------------- http
def split_base(base):
    u = urllib.parse.urlparse(base)
    if u.scheme != "http" or not u.hostname or not u.port:
        raise Abort("bad base url %r" % base)
    return u.hostname, u.port


def http_json(base, path, body, timeout):
    host, port = split_base(base)
    conn = http.client.HTTPConnection(host, port, timeout=cap(timeout))
    try:
        conn.request("POST", path, body=json.dumps(body), headers={"Content-Type": "application/json"})
        r = conn.getresponse()
        data = r.read()
        return r.status, data
    finally:
        conn.close()


def make_count_fn(base, timeout=900):
    def count(text):
        try:
            st, data = http_json(base, "/tokenize", {"content": text}, timeout)
            if st != 200:
                raise Unverified("/tokenize returned HTTP %s" % st)
            toks = json.loads(data)["tokens"]
            return len(toks)
        except Unverified:
            raise
        except Exception as e:
            raise Unverified("/tokenize failed: %r" % (e,))
    return count


def stream_request(base, body, timeout_s, raw_path=None):
    """POST a streaming chat completion and parse the SSE. Never raises for transport problems: they are in result['error'].
    result keys: status, content, reasoning, finish_reason, usage, timings, t_send, t_first, t_end, chunk_times (monotonic seconds),
    done, error ('timeout' | 'transport: ...' | None), error_body."""
    host, port = split_base(base)
    res = {"status": None, "content": "", "reasoning": "", "finish_reason": None, "usage": None, "timings": None, "t_send": time.monotonic(),
           "t_first": None, "t_end": None, "chunk_times": [], "done": False, "error": None, "error_body": None, "timeout_s": timeout_s}
    deadline = res["t_send"] + timeout_s
    raw = open(raw_path, "w") if raw_path else None
    conn = http.client.HTTPConnection(host, port, timeout=timeout_s)
    try:
        conn.request("POST", "/v1/chat/completions", body=json.dumps(body), headers={"Content-Type": "application/json"})
        r = conn.getresponse()
        res["status"] = r.status
        if r.status != 200:
            res["error_body"] = r.read(4096).decode("utf-8", "replace")
            return res
        while True:
            left = deadline - time.monotonic()
            if left <= 0:
                raise socket.timeout("overall client timeout")
            if conn.sock is not None:
                conn.sock.settimeout(left)
            line = r.readline()
            if not line:
                break
            now = time.monotonic()
            s = line.decode("utf-8", "replace").rstrip("\r\n")
            if raw:
                raw.write(s + "\n")
            if not s.startswith("data:"):
                continue
            payload = s[5:].strip()
            if payload == "[DONE]":
                res["done"] = True
                break
            try:
                ch = json.loads(payload)
            except ValueError:
                continue
            res["chunk_times"].append(now)
            if ch.get("usage"):
                res["usage"] = ch["usage"]
            if ch.get("timings"):
                res["timings"] = ch["timings"]
            for c in ch.get("choices") or []:
                d = c.get("delta") or {}
                if d.get("content"):
                    res["content"] += d["content"]
                if d.get("reasoning_content"):
                    res["reasoning"] += d["reasoning_content"]
                if (d.get("content") or d.get("reasoning_content")) and res["t_first"] is None:
                    res["t_first"] = now
                if c.get("finish_reason"):
                    res["finish_reason"] = c["finish_reason"]
    except (socket.timeout, TimeoutError):
        res["error"] = "timeout"
    except Exception as e:
        res["error"] = "transport: %r" % (e,)
    finally:
        res["t_end"] = time.monotonic()
        conn.close()
        if raw:
            raw.close()
    return res


# ---------------------------------------------------------------- checks
def extract_json_object(text):
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


def check_result(stream, resp):
    """stream: the dict from finish_stream; resp: the dict from stream_request.
    Returns (verdict, reasons). Every item is evaluated; FAIL beats UNVERIFIED beats PASS."""
    fails, unv = [], []
    if resp["error"] == "timeout":
        unv.append("UNVERIFIED-timeout: client timeout after %ss (never read as a context failure)" % resp.get("timeout_s"))
    elif resp["error"]:
        fails.append("transport error: %s" % resp["error"])
    elif resp["status"] != 200:
        fails.append("HTTP %s: %s" % (resp["status"], (resp.get("error_body") or "")[:200]))
    else:
        fr = resp["finish_reason"]
        if fr is None:
            unv.append("no finish_reason in the stream")
        elif fr != "stop":
            fails.append("finish_reason=%s (need stop)" % fr)
        u = resp["usage"]
        pt = u.get("prompt_tokens") if isinstance(u, dict) else None
        if isinstance(pt, bool) or not isinstance(pt, int):
            unv.append("usage.prompt_tokens missing or unreadable")
        elif pt < stream["floor"]:
            fails.append("usage.prompt_tokens=%d below the floor %d" % (pt, stream["floor"]))
        elif pt > stream["ceiling"]:
            fails.append("usage.prompt_tokens=%d above the ceiling %d" % (pt, stream["ceiling"]))
        if not isinstance(resp["content"], str) or resp["content"] == "":
            if fr == "stop":
                fails.append("empty answer content")
        else:
            got = extract_json_object(resp["content"])
            if got is None:
                fails.append("answer holds no JSON object: %r" % resp["content"][:120])
            else:
                for nd in stream["needles"]:
                    v = got.get(nd["name"])
                    if v is None or str(v).strip() != nd["code"]:
                        fails.append("needle %s: expected %s, got %r" % (nd["name"], nd["code"], v))
    verdict = FAIL if fails else (UNVERIFIED if unv else PASS)
    return verdict, fails + unv


def stream_metrics(resp, t0, others):
    tim = resp["timings"] if isinstance(resp.get("timings"), dict) else {}
    out = {"ttft_s": None if resp["t_first"] is None else round(resp["t_first"] - resp["t_send"], 3),
           "wall_s": None if resp["t_end"] is None else round(resp["t_end"] - resp["t_send"], 3),
           "prefill_tps": tim.get("prompt_per_second"), "decode_tps": tim.get("predicted_per_second"),
           "send_rel_s": round(resp["t_send"] - t0, 3)}
    ct = resp["chunk_times"]
    gaps = []
    if resp["t_first"] is not None:
        seq = [t for t in ct if t >= resp["t_first"]]
        gaps = list(zip(seq, seq[1:]))
    out["max_gap_s"] = round(max((b - a for a, b in gaps), default=0.0), 3)
    windows = []
    for o in others:
        s = o["t_send"]; e = o["t_first"] if o["t_first"] is not None else o["t_end"]
        if e is not None:
            windows.append((s, e))
    overl = [b - a for a, b in gaps if any(a < we and b > ws for ws, we in windows)]
    out["max_gap_during_other_prefill_s"] = round(max(overl, default=0.0), 3)
    return out


# ---------------------------------------------------------------- capacity criterion C1-C5 (plan section 3)
POLL_S = 5.0                                   # /slots poll interval (plan: every 5 s); a module constant so tests can shorten it
C3_MIN_TOTAL_AT_DEFAULT = 224000               # plan C3 for the default 2x89k + 2x23k shape (228,000 target tokens); scaled for other targets
FOLLOWUP_USER = "Repeat the three access codes as JSON."
FOLLOWUP_MAX_TOKENS = 256     # plan said 64; run 2 showed a pretty-printed 3-code JSON needs 55-66+ tokens (one answer was cut at 64). 256 = ~4x the observed 54-66, still tiny next to the cache check (prompt_n is unaffected)
PURGE_RE = re.compile(r"purging slot|failed to find free space in the KV cache")
SEL_RE = re.compile(r"selected slot by id \((\d+)\)")


def check_c1(resps):
    """C1 (necessary, not sufficient): all four first-turn requests were sent before the earliest first-turn end."""
    sends = [r.get("t_send") for r in resps]; ends = [r.get("t_end") for r in resps]
    if len(resps) != 4 or any(x is None for x in sends + ends):
        return UNVERIFIED, "C1 cannot be computed: a send or end stamp is missing"
    if max(sends) < min(ends):
        return PASS, "C1: last send %.1f s before the earliest end" % (min(ends) - max(sends))
    return FAIL, "C1: the last request was sent %.1f s after the earliest one had ended (not concurrently submitted)" % (max(sends) - min(ends))


def slot_rows_ok(rows, need_tokens=False):
    """a /slots reply is usable only if it is a list of four dicts with ids {0,1,2,3} and boolean is_processing (and int n_prompt_tokens when asked)"""
    if not isinstance(rows, list) or len(rows) != 4 or not all(isinstance(r, dict) for r in rows):
        return False
    if sorted(r.get("id") if isinstance(r.get("id"), int) else -1 for r in rows) != [0, 1, 2, 3]:
        return False
    if not all(isinstance(r.get("is_processing"), bool) for r in rows):
        return False
    if need_tokens and not all(isinstance(r.get("n_prompt_tokens"), int) and not isinstance(r.get("n_prompt_tokens"), bool) for r in rows):
        return False
    return True


def check_c2(polls):
    """C2: at least one /slots poll shows all four slots is_processing:true at once. polls = [{"rows": [...]} | {"error": "..."}]"""
    if not polls:
        return UNVERIFIED, "C2: no /slots poll was taken"
    valid = [p for p in polls if "rows" in p and slot_rows_ok(p["rows"])]
    errs = [p for p in polls if "rows" not in p or not slot_rows_ok(p["rows"])]
    if any(all(r["is_processing"] for r in p["rows"]) for p in valid):
        return PASS, "C2: a poll shows all four slots busy (%d polls, %d unusable)" % (len(polls), len(errs))
    if not valid:
        return UNVERIFIED, "C2: no usable /slots poll (%d failed or unparseable): %s" % (len(errs), (errs[0].get("error") or "unparseable rows"))
    if errs:
        return UNVERIFIED, "C2: no poll showed four busy slots, but %d poll(s) failed or were unparseable, so serial service is not proven" % len(errs)
    return FAIL, "C2: %d polls, none shows four busy slots at once (serial service)" % len(valid)


def check_c3(rows, resps, min_total):
    """C3: after the first turns, every slot is idle and holds at least its session's prompt, and the four hold >= min_total tokens."""
    if rows is None or not slot_rows_ok(rows, need_tokens=True):
        return UNVERIFIED, "C3: /slots read after the first turns missing or unparseable"
    pts = []
    for r in resps:
        u = r.get("usage")
        pt = u.get("prompt_tokens") if isinstance(u, dict) else None
        if isinstance(pt, bool) or not isinstance(pt, int):
            return UNVERIFIED, "C3: a first turn has no usage.prompt_tokens"
        pts.append(pt)
    by = {r["id"]: r for r in rows}
    bad = []
    for i in range(4):
        if by[i]["is_processing"]:
            bad.append("slot %d still processing" % i)
        if by[i]["n_prompt_tokens"] < pts[i]:
            bad.append("slot %d holds %d < its prompt %d (context dropped)" % (i, by[i]["n_prompt_tokens"], pts[i]))
    tot = sum(by[i]["n_prompt_tokens"] for i in range(4))
    if tot < min_total:
        bad.append("slots hold %d tokens in total < %d" % (tot, min_total))
    if bad:
        return FAIL, "C3: contexts not retained (eviction): " + "; ".join(bad)
    return PASS, "C3: slots hold %d tokens in total (>= %d), each at least its prompt" % (tot, min_total)


def followup_body(first_body, assistant_text, i, model):
    return {"model": model, "messages": first_body["messages"] + [{"role": "assistant", "content": assistant_text}, {"role": "user", "content": FOLLOWUP_USER}],
            "id_slot": i, "temperature": 0, "presence_penalty": 0, "max_tokens": FOLLOWUP_MAX_TOKENS, "cache_prompt": True, "stream": True,
            "stream_options": {"include_usage": True}, "chat_template_kwargs": {"enable_thinking": False}}


def follow_up(base, i, first_body, assistant_text, model, out_dir, name):
    """C4 turn for session i (sequential, 900 s timeout capped by the deadline). Returns the stream_request result."""
    body = followup_body(first_body, assistant_text, i, model)
    with open(os.path.join(out_dir, "request_%s_followup.json" % name), "w") as f:
        json.dump(body, f)
    return stream_request(base, body, cap(900), os.path.join(out_dir, "response_%s_followup.sse" % name))


def check_c4(fu, first, stream):
    """C4: the follow-up reuses >= 99 % of the first turn's context from cache and returns the same three codes."""
    if fu is None:
        return UNVERIFIED, "C4 %s: no follow-up was run" % stream["name"]
    if fu["error"] == "timeout":
        return UNVERIFIED, "C4 %s: follow-up timed out" % stream["name"]
    if fu["error"]:
        return FAIL, "C4 %s: follow-up transport error %s" % (stream["name"], fu["error"])
    if fu["status"] != 200:
        return FAIL, "C4 %s: follow-up HTTP %s" % (stream["name"], fu["status"])
    if fu.get("finish_reason") != "stop":
        # a truncated (length) or unfinished answer says nothing about the cache: never FAIL on it, never PASS
        return UNVERIFIED, "C4 %s: follow-up finish_reason=%r (not stop): the answer is incomplete, so the cache check cannot be judged" % (stream["name"], fu.get("finish_reason"))
    u, t = first.get("usage"), fu.get("timings")
    pt = u.get("prompt_tokens") if isinstance(u, dict) else None
    cache_n = t.get("cache_n") if isinstance(t, dict) else None
    prompt_n = t.get("prompt_n") if isinstance(t, dict) else None
    det = fu["usage"].get("prompt_tokens_details") if isinstance(fu.get("usage"), dict) else None
    cached = det.get("cached_tokens") if isinstance(det, dict) else None
    isint = lambda v: isinstance(v, int) and not isinstance(v, bool)
    if not all(isint(v) for v in (pt, cache_n, prompt_n, cached)):
        return UNVERIFIED, "C4 %s: a required field is missing (first usage.prompt_tokens, timings.cache_n, timings.prompt_n, usage.prompt_tokens_details.cached_tokens)" % stream["name"]
    bad = []
    if cache_n < 0.99 * pt: bad.append("cache_n %d < 99%% of %d (re-prefilled)" % (cache_n, pt))
    if cached != cache_n: bad.append("cached_tokens %d != cache_n %d" % (cached, cache_n))
    if prompt_n > 0.02 * pt + 200: bad.append("prompt_n %d > %.0f" % (prompt_n, 0.02 * pt + 200))
    got = extract_json_object(fu["content"]) if isinstance(fu.get("content"), str) else None
    if got is None:
        bad.append("no JSON object in the follow-up answer")
    else:
        for nd in stream["needles"]:
            if str(got.get(nd["name"], "")).strip() != nd["code"]:
                bad.append("code of %s not repeated" % nd["name"])
    if bad:
        return FAIL, "C4 %s: contexts not retained (eviction): %s" % (stream["name"], "; ".join(bad))
    return PASS, "C4 %s: cache_n %d of %d, prompt_n %d" % (stream["name"], cache_n, pt, prompt_n)


def check_c5(log_slice):
    """C5: no purge / free-space line in the shape window of server.log and exactly 8 'selected slot by id' lines, ids {0,1,2,3} twice each.
    log_slice is the text of the window, or None when the log could not be read."""
    if log_slice is None:
        return UNVERIFIED, "C5: server.log unreadable"
    purges = [l for l in log_slice.splitlines() if PURGE_RE.search(l)]
    if purges:
        return FAIL, "C5: %d eviction line(s), contexts not retained (eviction): %s" % (len(purges), purges[0][:160])
    ids = sorted(int(m.group(1)) for m in SEL_RE.finditer(log_slice))
    if ids != [0, 0, 1, 1, 2, 2, 3, 3]:
        return UNVERIFIED, "C5: 'selected slot by id' lines are %s, expected each of 0-3 twice" % ids
    return PASS, "C5: no purge or free-space line; 8 slot-by-id selections, each id twice"


def get_slots(base):
    host, port = split_base(base)
    c = http.client.HTTPConnection(host, port, timeout=cap(10))
    try:
        c.request("GET", "/slots"); r = c.getresponse(); data = r.read()
        if r.status != 200:
            raise OSError("/slots HTTP %s" % r.status)
        return json.loads(data)
    finally:
        c.close()


def poll_slots(base, stop, polls, path):
    """thread body: GET /slots every POLL_S until `stop` is set; every result (or error row) is appended to polls and to slots_poll.jsonl.
    Runs inside the registered probe pid; only ever talks to `base` (the allowed localhost:8401); capped by the deadline. These GETs are not
    completions: the server logs no 'new prompt' line for them, so count_requests.sh does not see them."""
    with open(path, "a") as f:
        while True:
            row = {"t": time.time()}
            try:
                row["rows"] = get_slots(base)
            except Exception as e:
                row["error"] = "%s: %r" % (type(e).__name__, e)
            polls.append(row)
            f.write(json.dumps(row) + "\n"); f.flush()
            if stop.wait(POLL_S):
                return


def log_line_count(path):
    try:
        with open(path, "rb") as f:
            return sum(1 for _ in f)
    except Exception:
        return None


def log_slice(path, start):
    if start is None:
        return None
    try:
        with open(path, errors="replace") as f:
            return "".join(f.readlines()[start:])
    except Exception:
        return None


def run_guard(launch_epoch):
    g = os.environ.get("GUARD_FN", os.path.join(HERE, "guard_fn.sh"))
    try:
        r = subprocess.run([g, "--since", str(launch_epoch)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=cap(120))
    except Exception as e:
        return UNVERIFIED, "guard could not run: %r" % (e,)
    out = r.stdout.decode("utf-8", "replace")
    if r.returncode == 0 and out.startswith("guard"):
        return PASS, "guard clean"
    if "AMDERR" in out:
        return FAIL, "kernel event since launch: %s" % out.strip()[:400]
    return UNVERIFIED, "guard failed rc=%s: %s" % (r.returncode, out.strip()[:400])


def post_checks(args, base, model):
    """The PASS items outside the stream itself. Returns [(verdict, text)]."""
    res = []
    try:
        os.kill(args.pid, 0)
        res.append((PASS, "pid %d alive" % args.pid))
    except ProcessLookupError:
        res.append((FAIL, "server pid %d is gone" % args.pid))
    except PermissionError:
        res.append((PASS, "pid %d alive (not ours)" % args.pid))
    except Exception as e:
        res.append((UNVERIFIED, "pid check failed: %r" % (e,)))
    try:
        host, port = split_base(base)
        c = http.client.HTTPConnection(host, port, timeout=cap(30))
        c.request("GET", "/health"); r = c.getresponse(); r.read(); c.close()
        res.append((PASS, "/health 200") if r.status == 200 else (FAIL, "/health returned %s" % r.status))
    except Unverified as e:
        res.append((UNVERIFIED, str(e)))
    except Exception as e:
        res.append((FAIL, "/health failed: %r" % (e,)))
    append_sent(args.sent_log, "followup", 1)
    fb = {"model": model, "messages": [{"role": "user", "content": "Name one fact about the moon."}], "max_tokens": 16, "temperature": 0,
          "presence_penalty": 0, "stream": False}
    try:
        st, data = http_json(base, "/v1/chat/completions", fb, 600)
        m = json.loads(data)["choices"][0]["message"] if st == 200 else None
        ok = bool(m) and ((isinstance(m.get("content"), str) and m["content"].strip()) or (isinstance(m.get("reasoning_content"), str) and m["reasoning_content"].strip()))
        res.append((PASS, "follow-up answered") if ok else (FAIL, "follow-up HTTP %s / empty answer" % st))
    except Unverified as e:
        res.append((UNVERIFIED, "follow-up not sent: %s" % e))
    except (socket.timeout, TimeoutError):
        res.append((UNVERIFIED, "follow-up timed out"))
    except Exception as e:
        res.append((FAIL, "follow-up failed: %r" % (e,)))
    res.append(run_guard(args.launch_epoch))
    try:
        txt = open(args.server_log, errors="replace").read()
        if not txt:
            res.append((UNVERIFIED, "server.log is empty"))
        else:
            m = BAD_SERVER_LOG.search(txt)
            res.append((FAIL, "server.log contains %r" % m.group(0)) if m else (PASS, "server.log clean"))
    except Exception as e:
        res.append((UNVERIFIED, "server.log unreadable: %r" % (e,)))
    return res


def append_sent(path, what, n):
    with open(path, "a") as f:
        f.write("%s probe=%s streams=%d\n" % (datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), what, n))


# ---------------------------------------------------------------- main
def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=["single", "shape"])
    p.add_argument("--base-url", default=ALLOWED_BASE)
    p.add_argument("--run-dir", required=True, help="RUN_DIR of the launch; this probe registers its pid in RUN_DIR/harness_pids.txt")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--launch-epoch", required=True, type=float)
    p.add_argument("--server-log", required=True)
    p.add_argument("--pid", required=True, type=int)
    p.add_argument("--sent-log", required=True)
    p.add_argument("--prompt-tokens", type=int, default=None)
    p.add_argument("--small-tokens", type=int, default=23000)
    p.add_argument("--max-tokens", type=int, default=None)
    p.add_argument("--timeout", type=float, default=7200.0)
    p.add_argument("--deadline-epoch", type=float, required=True)
    p.add_argument("--floor", type=int, default=None)
    p.add_argument("--ceiling", type=int, default=None)
    p.add_argument("--stagger-s", type=float, default=30.0)
    p.add_argument("--filler-git", default="<llama.cpp-vulkan>")
    p.add_argument("--filler-rev", default="6ef57cca")
    return p.parse_args(argv)


def register_pid(run_dir):
    """peer attribution (sampler_fn.sh) needs this process in RUN_DIR/harness_pids.txt; fail closed if it cannot be written"""
    f = os.path.join(run_dir, "harness_pids.txt")
    try:
        with open(f, "a") as fh:
            fh.write("%d\n" % os.getpid())
        if str(os.getpid()) not in open(f).read().split():
            raise OSError("pid not found after writing")
    except Exception as e:
        raise Abort("cannot register pid in %s: %r" % (f, e))


def run(argv, count_fn=None):
    a = parse_args(argv)
    if a.base_url != ALLOWED_BASE:
        raise Abort("base url must be %s (got %s)" % (ALLOWED_BASE, a.base_url))
    if a.timeout <= 0 or a.pid <= 0:
        raise Abort("timeout and pid must be positive")
    register_pid(a.run_dir)
    global DEADLINE
    DEADLINE = a.deadline_epoch
    timeout, cut = a.timeout, False
    left = DEADLINE - time.time()
    if left < timeout:
        timeout, cut = left, True
    if timeout < 60:
        print("UNVERIFIED-timeout: only %.0f s left before the deadline; nothing sent" % timeout)
        return 3
    if os.path.exists(os.path.join(a.out_dir, "expected.json")):
        raise Abort("%s already holds expected.json; use a fresh --out-dir" % a.out_dir)
    os.makedirs(a.out_dir, exist_ok=True)
    count_fn = count_fn or make_count_fn(a.base_url)
    full, names = list_filler(a.filler_git, a.filler_rev)
    stride = max(1, len(names) // 4)
    if a.mode == "single":
        t = a.prompt_tokens or 189000
        floor = a.floor if a.floor is not None else t - 4000
        ceil_ = a.ceiling if a.ceiling is not None else t + 3500
        specs = [("single", t, a.seed, 0, floor, ceil_, a.max_tokens or 256, 0.0)]
    else:
        big, small = a.prompt_tokens or 89000, a.small_tokens
        mt = a.max_tokens or 1000
        specs = []
        for i, (nm, t, d) in enumerate([("s1_big", big, 0.0), ("s2_big", big, 0.0), ("s3_small", small, a.stagger_s), ("s4_small", small, a.stagger_s)]):
            floor = a.floor if a.floor is not None else t - 1500
            ceil_ = a.ceiling if a.ceiling is not None else t + 1500
            specs.append((nm, t, a.seed * 10 + i, i, floor, ceil_, mt, d))
    streams = []
    for nm, t, sd, i, floor, ceil_, mt, d in specs:
        streams.append(build_stream(nm, t, sd, i, count_fn, a.filler_git, full, names, stride, floor, ceil_, mt, d))
    # no two streams may share a prefix (a shared prefix would be served from the cache and test nothing)
    heads = [s["prompt"][:2000] for s in streams]
    if len(set(heads)) != len(heads):
        raise Abort("two prompts share their first 2000 characters")
    exp = {"mode": a.mode, "seed": a.seed, "launch_epoch": a.launch_epoch, "filler_commit": full, "timeout_s": timeout, "timeout_cut_to_deadline": cut,
           "streams": [{k: v for k, v in s.items() if k != "prompt"} for s in streams]}
    with open(os.path.join(a.out_dir, "expected.json"), "w") as f:
        json.dump(exp, f, indent=1)
    bodies = []
    for s in streams:
        body = {"model": a.model, "messages": [{"role": "user", "content": s["prompt"]}], "temperature": 0, "presence_penalty": 0,
                "max_tokens": s["max_tokens"], "stream": True, "stream_options": {"include_usage": True},
                "chat_template_kwargs": {"enable_thinking": False}}
        if a.mode == "shape":
            body["id_slot"] = len(bodies)            # session i = 0..3: the two big sessions are slots 0 and 1, the two small ones 2 and 3
        with open(os.path.join(a.out_dir, "request_%s.json" % s["name"]), "w") as f:
            json.dump(body, f)
        bodies.append(body)
    append_sent(a.sent_log, a.mode, len(streams))
    t0 = time.monotonic()
    out = {}

    def work(s, body):
        if s["delay_s"] > 0:
            time.sleep(s["delay_s"])
        try:
            tm = min(timeout, DEADLINE - time.time())      # recomputed at send time: sizing and the stagger have used some of the window
            if tm <= 1:
                raise socket.timeout("deadline passed before send")
            out[s["name"]] = stream_request(a.base_url, body, tm, os.path.join(a.out_dir, "response_%s.sse" % s["name"]))
        except Exception as e:  # never lose a stream silently
            out[s["name"]] = {"status": None, "content": "", "reasoning": "", "finish_reason": None, "usage": None, "timings": None,
                              "t_send": time.monotonic(), "t_first": None, "t_end": time.monotonic(), "chunk_times": [], "done": False,
                              "error": "timeout" if isinstance(e, (socket.timeout, TimeoutError)) else "internal: %r" % (e,), "error_body": None, "timeout_s": timeout}
    ths = [threading.Thread(target=work, args=(s, b)) for s, b in zip(streams, bodies)]
    polls, stop_poll, log0 = [], threading.Event(), log_line_count(a.server_log)
    pth = None
    if a.mode == "shape":
        pth = threading.Thread(target=poll_slots, args=(a.base_url, stop_poll, polls, os.path.join(a.out_dir, "slots_poll.jsonl")), daemon=True)
        pth.start()
    for th in ths:
        th.start()
    for th in ths:
        th.join()
    if pth is not None:
        stop_poll.set(); pth.join(timeout=30)
    results, verdicts = [], []
    for s in streams:
        r = out[s["name"]]
        v, why = check_result(s, r)
        m = stream_metrics(r, t0, [out[o["name"]] for o in streams if o is not s])
        verdicts.append(v)
        results.append({"name": s["name"], "verdict": v, "reasons": why, "usage": r["usage"], "finish_reason": r["finish_reason"],
                        "answer": r["content"][:2000], "metrics": m, "error": r["error"], "status": r["status"]})
        print("%s: %s %s %s" % (s["name"], v, json.dumps(m), "; ".join(why)))
    cap_res = {}
    if a.mode == "shape":
        resps = [out[s["name"]] for s in streams]
        cap_res["C1"] = check_c1(resps)
        cap_res["C2"] = check_c2(polls)
        try:
            rows_after = get_slots(a.base_url)
        except Exception as e:
            rows_after = None
            print("C3 /slots read failed: %r" % (e,))
        min_total = C3_MIN_TOTAL_AT_DEFAULT * sum(s["target_tokens"] for s in streams) / 228000.0
        cap_res["C3"] = check_c3(rows_after, resps, min_total)
        fus = []
        for i, (s, r) in enumerate(zip(streams, resps)):
            if r["error"] or r["status"] != 200 or not r["content"]:
                fus.append(None); continue          # no assistant turn to build on; C4 is UNVERIFIED for this session (the first turn already fails)
            append_sent(a.sent_log, "shape-followup-%s" % s["name"], 1)
            try:
                fus.append(follow_up(a.base_url, i, bodies[i], r["content"], a.model, a.out_dir, s["name"]))
            except Unverified:
                fus.append({"error": "timeout", "status": None})
            except Exception as e:
                fus.append({"error": "transport: %r" % (e,), "status": None})
        c4 = [check_c4(fu, r, s) for fu, r, s in zip(fus, resps, streams)]
        cap_res["C4"] = (worst([v for v, _ in c4]), " | ".join(t for _, t in c4))
        cap_res["C5"] = check_c5(log_slice(a.server_log, log0))
    post = post_checks(a, a.base_url, a.model)
    for k in sorted(cap_res):
        post.append(cap_res[k])
    for v, txt in post:
        print("post-check: %s %s" % (v, txt))
    final = worst(verdicts + [v for v, _ in post])
    with open(os.path.join(a.out_dir, "result.json"), "w") as f:
        json.dump({"verdict": final, "streams": results, "post_checks": [{"verdict": v, "text": t} for v, t in post],
                   "capacity": {k: {"verdict": v, "text": t} for k, (v, t) in cap_res.items()}}, f, indent=1)
    print("RESULT: %s (see %s)" % (final, os.path.join(a.out_dir, "result.json")))
    return EXITS[final]


def main(argv):
    try:
        return run(argv)
    except Abort as e:
        print("ABORT: %s" % e, file=sys.stderr)
        return 2
    except Unverified as e:
        print("UNVERIFIED: %s" % e)
        return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
