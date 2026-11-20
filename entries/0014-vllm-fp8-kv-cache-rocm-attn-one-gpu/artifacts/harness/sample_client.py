#!/usr/bin/env python3
"""sample_client.py -- the fixed-prompt temperature-0 output sample (cell sample_t0 of cells.sh), saved for a later fp16-versus-fp8 comparison.
Called by cells.sh exactly like bench_conc.py is (same EP / CA / --seed / --out arguments): the flags --vllm and --tokens-per-char are accepted and ignored; --url, --model, --max-tokens, --no-think, --seed, --out are used.
ONE request: a deterministic synthetic record table (stdlib only, ~5-6k tokens, identical in every run; its sha256 is stored in the row) followed by two lookup questions, temperature 0, streamed. The output text goes to <dir of --out>/sample_t0_output_seed<N>.txt (created exclusively),
one row goes to --out with the same keys cells.sh checks for every cell (status, seed, ttft_s) plus prompt_sha256, output_sha256, completion_tokens, finish_reason.
status ok only if the stream ended with a finish_reason, the usage block gave completion_tokens > 0, the content is not empty, and no reasoning chunk appeared with --no-think. Anything else is a row with another status (never ok), the client still exits 0, so cells.sh ends the cell as exit 26 (run partial) and the run goes on.
Exit 2 = bad arguments. No retries.
"""
import argparse, hashlib, json, os, sys, time, urllib.request

CITIES = ["Lyon", "Turin", "Porto", "Graz", "Split", "Tartu", "Bergen", "Cork", "Leeds", "Ghent", "Brno", "Kiel"]
TAGS = ["amber", "violet", "cobalt", "ochre", "teal", "umber", "ivory", "coral"]
N_RECORDS = 240


def build_prompt():
    rows = ["Below is a fixed table of records. Read it and answer the two questions at the end."]
    for i in range(N_RECORDS):
        h = hashlib.sha256(("rec%d" % i).encode()).hexdigest()
        rows.append("Record %04d: code=%s city=%s tag=%s" % (i, h[:8], CITIES[int(h[8:10], 16) % len(CITIES)], TAGS[int(h[10:12], 16) % len(TAGS)]))
    rows.append("Question 1: what is the code of record 0137? Question 2: give the city and the tag of records 0010, 0011 and 0012, then say in one sentence which tag appears most often among those three. Answer briefly and exactly.")
    return "\n".join(rows)


def parse_sse(lines, t0, now=time.monotonic):
    """lines: iterable of bytes/str SSE lines. Returns dict(content, reasoning_chunks, finish, usage, first_content_s, done)."""
    st = {"content": [], "reasoning_chunks": 0, "finish": None, "usage": None, "first_content_s": None, "done": False}
    for raw in lines:
        l = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else raw
        l = l.strip()
        if not l.startswith("data:"):
            continue
        d = l[5:].strip()
        if d == "[DONE]":
            st["done"] = True; continue
        try:
            j = json.loads(d)
        except Exception:
            continue
        if j.get("usage"):
            st["usage"] = j["usage"]
        for ch in j.get("choices") or []:
            dl = ch.get("delta") or {}
            if dl.get("content"):
                if st["first_content_s"] is None:
                    st["first_content_s"] = now() - t0
                st["content"].append(dl["content"])
            if dl.get("reasoning_content") or dl.get("reasoning"):
                st["reasoning_chunks"] += 1
            if ch.get("finish_reason"):
                st["finish"] = ch["finish_reason"]
    return st


def make_row(a, prompt, st, total_s, err):
    text = "".join(st["content"]) if st else ""
    us = (st or {}).get("usage") or {}
    ct = us.get("completion_tokens")
    row = {"cell": "sample_t0", "seed": a.seed, "stream": 0, "temperature": 0, "max_tokens": a.max_tokens, "model": a.model,
           "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest(), "prompt_chars": len(prompt),
           "output_sha256": hashlib.sha256(text.encode()).hexdigest(), "output_chars": len(text), "completion_tokens": ct,
           "prompt_tokens": us.get("prompt_tokens"), "cached_tokens": ((us.get("prompt_tokens_details") or {}).get("cached_tokens")),
           "finish_reason": (st or {}).get("finish"), "ttft_s": (st or {}).get("first_content_s"), "total_s": total_s, "reasoning_chunks": (st or {}).get("reasoning_chunks")}
    if err:
        row["status"] = "error"; row["error"] = err[:300]
    elif not st["finish"]:
        row["status"] = "truncated"
    elif not (isinstance(ct, int) and not isinstance(ct, bool) and ct > 0):
        row["status"] = "no_usage"; row["error"] = "no usage.completion_tokens"
    elif not text.strip():
        row["status"] = "empty_output"; row["error"] = "the stream finished with no content"
    elif a.no_think and st["reasoning_chunks"] > 0:
        row["status"] = "reasoning_leak"; row["error"] = "%d reasoning chunks with --no-think" % st["reasoning_chunks"]
    elif not isinstance(row["ttft_s"], (int, float)):
        row["status"] = "invalid:no_first_content_time"
    else:
        row["status"] = "ok"
    return row


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True); ap.add_argument("--model", default=None); ap.add_argument("--max-tokens", type=int, default=300)
    ap.add_argument("--no-think", action="store_true"); ap.add_argument("--seed", type=int, default=0); ap.add_argument("--out", required=True)
    ap.add_argument("--vllm", action="store_true"); ap.add_argument("--tokens-per-char", type=float, default=0.27); ap.add_argument("--timeout", type=float, default=500)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    prompt = build_prompt()
    if a.dry_run:
        print("sample_client dry-run: prompt %d chars sha256 %s, ~%d tokens at %.2f tokens/char; max_tokens %d; sends nothing" % (len(prompt), hashlib.sha256(prompt.encode()).hexdigest(), int(len(prompt) * a.tokens_per_char), a.tokens_per_char, a.max_tokens))
        return 0
    odir = os.path.dirname(os.path.abspath(a.out)); ofile = os.path.join(odir, "sample_t0_output_seed%d.txt" % a.seed)
    if os.path.exists(ofile):
        print("ABORT: %s exists already" % ofile); return 2
    body = {"messages": [{"role": "user", "content": prompt}], "stream": True, "max_tokens": a.max_tokens, "temperature": 0, "stream_options": {"include_usage": True}}
    if a.model: body["model"] = a.model
    if a.no_think: body["chat_template_kwargs"] = {"enable_thinking": False}
    t0 = time.monotonic(); st = None; err = None
    try:
        req = urllib.request.Request(a.url.rstrip("/") + "/v1/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Accept": "text/event-stream"})
        with urllib.request.urlopen(req, timeout=a.timeout) as r:
            st = parse_sse(r, t0)
    except Exception as e:
        err = "%s: %s" % (type(e).__name__, e)
    total = time.monotonic() - t0
    if st is None: st = {"content": [], "reasoning_chunks": 0, "finish": None, "usage": None, "first_content_s": None, "done": False}
    row = make_row(a, prompt, st, total, err)
    with open(ofile, "x") as f: f.write("".join(st["content"]))
    row["output_file"] = os.path.basename(ofile)
    with open(a.out, "a") as f: f.write(json.dumps(row) + "\n")
    print("sample_t0 seed %d status %s completion_tokens %s finish %s ttft_s %s output_sha256 %s" % (a.seed, row["status"], row["completion_tokens"], row["finish_reason"], row["ttft_s"], row["output_sha256"][:16]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
