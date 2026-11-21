#!/usr/bin/env python3
"""assert_run.py --log FILE --kv auto|fp8 --maxlen N --backend ROCM_ATTN|TRITON_ATTN --cgmode FULL_DECODE_ONLY|NONE --hwq 1|2 --mtp 0|2 --container-env FILE [--launch docker_cmd.txt] [--need-batch4 --batch4-rows bench.jsonl]
Proves from a vLLM server log (and the container's recorded environment) the configuration that was ACTUALLY in effect, never from the launch line alone. Prints ASSERT=PASS|MISMATCH|UNPROVEN; exit 0 | 1 | 3 (2 = log unreadable); anything but PASS fails the run closed."""
import argparse, datetime, json, re, sys

SEL_A = re.compile(r"Using ([A-Z][A-Z0-9_]*) backend \(selected via --attention-backend\)")
SEL_B = re.compile(r"Using ([A-Z][A-Z0-9_]*) backend out of potential backends: \[([^\]]*)\]")
SEL_C = re.compile(r"Found incompatible backend\(s\) \[([^\]]*)\] with \S+\. Overriding with ([A-Z][A-Z0-9_]*) out of potential backends: \[([^\]]*)\]")
PIN_D = re.compile(r"pinning the attention backend to ([A-Z][A-Z0-9_]*)")
REFUSE_F = re.compile(r"Selected backend \S+ is not valid for this configuration\. Reason: (\[[^\]]*\])")
NOVALID = re.compile(r"No valid attention backend found")
CFG = re.compile(r"Initializing a V1 LLM engine")
NDA = re.compile(r"non-default args: ")
FP8V = re.compile(r"Using (\S+) data type to store kv cache")
BLOCK = re.compile(r"Setting attention block size to (\d+) tokens|Padding mamba page size by|kv lcm block sizes|GPU KV cache size:|Available KV cache memory:|Maximum concurrency")
FIT = re.compile(r"estimated maximum model length|larger than the available KV cache memory|No available memory for the cache blocks|larger than the maximum number of tokens that can be stored in KV cache")
OTHER_ERR = re.compile(r"Engine core initialization failed|EngineCore failed|Traceback \(most recent call last\)")
RES_ERR = re.compile(r"HSA_STATUS_ERROR_OUT_OF_RESOURCES|too many resources requested for launch")
CAPTURE_LINE = re.compile(r"Capturing (?:prefill |decode )?CUDA graphs|Capturing model for speculator")
SKIP_CAPTURE = re.compile(r"Skipping encoder and decoder CUDA graph capture")
CG_IN_CFG = re.compile(r"'cudagraph_mode': <CUDAGraphMode\.([A-Z_]+)")
SPEC_IN_CFG = re.compile(r"speculative_config=(None|SpeculativeConfig\([^)]*\))")
DRAFT_FUSED = re.compile(r"Fused multi-step draft decode is not supported by attention backend\(s\) ([A-Z0-9_, ]+?);")
RUNNING = re.compile(r"Running: (\d+) reqs")
HSA_QUEUE = re.compile(r"HWq=0x[0-9a-fA-F]+, id=(\d+)")
READY = re.compile(r"Application startup complete")
ACCESS = re.compile(r'^INFO:\s+\S+ - "(?:GET|POST|HEAD) \S+ HTTP/[0-9.]+" \d{3}')
STATS = re.compile(r"(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d) \[loggers\.py:\d+\] Engine \d+: Avg prompt throughput: ([0-9.]+) tokens/s, Avg generation throughput: ([0-9.]+) tokens/s, Running: (\d+) reqs")
SPECM = re.compile(r"(\d\d)-(\d\d) (\d\d):(\d\d):(\d\d) \[metrics\.py:\d+\] SpecDecoding metrics: .*?, Drafted: (\d+) tokens")
STATS_INTERVAL_S = 10; TICK_SLACK_S = 3; MIN_CHUNKS = 5; MAX_GAP_S = 5.0     # the stats interval and the tolerances of the batch-of-four proof


def _sec(ts):
    return (datetime.datetime(2000, *ts) - datetime.datetime(2000, 1, 1)).total_seconds()


def tick_epoch(ts, ref):
    """UTC epoch of a log stamp (month, day, hour, minute, second) given without a year: the year that puts it nearest to ref (a client timestamp of the same run)."""
    ry = datetime.datetime.fromtimestamp(ref, datetime.timezone.utc).year; best = None
    for y in (ry - 1, ry, ry + 1):
        try: e = datetime.datetime(y, *ts, tzinfo=datetime.timezone.utc).timestamp()
        except ValueError: continue
        if best is None or abs(e - ref) < abs(best - ref): best = e
    return best


def stream_covers(s, lo, hi):
    """True if the sorted chunk timestamps s show the stream emitting through [lo, hi+1]: enough chunks, active at both ends, no long gap."""
    inn = [x for x in s if lo <= x <= hi + 1]
    if len(inn) < MIN_CHUNKS or inn[0] > lo + TICK_SLACK_S or inn[-1] < hi - TICK_SLACK_S: return False
    return max(b - a for a, b in zip(inn, inn[1:])) <= MAX_GAP_S


def batch4_proof(path, ticks):
    """(proven, text). Evidence only from the run's own server-log stats ticks and the cell client's own per-stream rows; see the header."""
    try: rows = [json.loads(l) for l in open(path, errors="replace") if l.strip()]
    except Exception as e: return False, "the per-stream rows file is unreadable (%s)" % str(e)[:100]
    ok = [r for r in rows if isinstance(r, dict) and r.get("status") == "ok"]
    if len(ok) != 4 or len({r.get("stream") for r in ok}) != 4: return False, "need exactly 4 status-ok rows of 4 distinct streams in the rows file, have %d ok of %d rows" % (len(ok), len(rows))
    series = []
    for r in ok:
        try: s = sorted(float(x[0]) for x in r.get("chunk_log") or [])
        except Exception: s = []
        if len(s) < MIN_CHUNKS: return False, "stream %s has no usable chunk_log (per-chunk timestamps)" % r.get("stream")
        series.append(s)
    n4 = ng = nd = 0; good = []
    for t in ticks:
        if t["running"] < 4: continue
        n4 += 1
        if t["gen"] <= 0: continue
        if t["prompt"] > 0: continue
        ng += 1
        if not t["drafted"]: continue
        nd += 1
        hi = tick_epoch(t["ts"], series[0][0]); lo = hi - STATS_INTERVAL_S
        if not all(stream_covers(s, lo, hi) for s in series): continue
        good.append((t, [len([x for x in s if lo <= x <= hi + 1]) for s in series]))
    if not good:
        return False, "no 10-second stats interval qualifies: %d tick(s) with Running >= 4, %d of them with generation > 0 and no prompt tokens, %d of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interval (a decode window shorter than one stats interval cannot be resolved by 10-second stats)" % (n4, ng, nd)
    t, per = good[0]
    return True, "stats tick %02d-%02d %02d:%02d:%02d (10 s interval): Running: %d reqs, generation %.1f tokens/s, prompt 0.0 tokens/s, SpecDecoding Drafted: %d tokens; the four client streams emitted %s chunks in it; %d qualifying tick(s). Not shown: the launch shape of the draft head" % (t["ts"] + (t["running"], t["gen"], t["drafted"], "/".join(str(x) for x in per), len(good)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True); ap.add_argument("--kv", required=True, choices=["auto", "fp8"])
    ap.add_argument("--maxlen", required=True, type=int); ap.add_argument("--launch", default=None)
    ap.add_argument("--backend", required=True, choices=["ROCM_ATTN", "TRITON_ATTN"]); ap.add_argument("--cgmode", required=True, choices=["FULL_DECODE_ONLY", "NONE"])
    ap.add_argument("--hwq", required=True, choices=["1", "2"]); ap.add_argument("--mtp", required=True, choices=["0", "2"]); ap.add_argument("--container-env", required=True)
    ap.add_argument("--need-batch4", action="store_true"); ap.add_argument("--batch4-rows", default=None)
    a = ap.parse_args(); WANT = a.backend
    try:
        raw = open(a.log, errors="replace", newline="").read(); lines = raw.splitlines(); lno = []; n_ = 1      # lno: the physical line number (grep -n) of each segment; progress bars separated by \r count as one physical line
        for seg in raw.splitlines(True): lno.append(n_); n_ += seg.count("\n")
    except Exception as e:
        print("ASSERT=UNPROVEN"); print("ASSERT_REASON=log unreadable: %s" % e); return 2
    if not any(l.strip() for l in lines):
        print("ASSERT=UNPROVEN"); print("ASSERT_REASON=log is empty"); return 2
    mism, unp, ev = [], [], []
    cfg_kv, cfg_len, sel, pins, refusals = [], [], [], [], []
    nda_line = None; fp8v = []; blk = []; fit = False; novalid = False; other_err = []
    cfg_cg = []; cfg_spec = []; cap_lines = 0; skip_line = False; draft_names = []; max_running = 0; hsa_ids = []; res_err_first = None; cap_before_res = False; cap_seen = False
    res_idx = None; ready_idx = None; cfg_idx = None; ticks = []
    for i, l in enumerate(lines):
        if CFG.search(l):
            if cfg_idx is None: cfg_idx = i
            k = re.search(r"\bkv_cache_dtype=([A-Za-z0-9_]+)", l); m = re.search(r"\bmax_seq_len=(\d+)", l); cg = CG_IN_CFG.search(l); sp = SPEC_IN_CFG.search(l)
            cfg_kv.append(k.group(1) if k else None); cfg_len.append(int(m.group(1)) if m else None); cfg_cg.append(cg.group(1) if cg else None); cfg_spec.append(sp.group(1) if sp else None); ev.append("CFG: " + l[:60] + " ... kv_cache_dtype=%s max_seq_len=%s cudagraph_mode=%s" % (k.group(1) if k else "?", m.group(1) if m else "?", cg.group(1) if cg else "?"))
        if CAPTURE_LINE.search(l): cap_lines += 1; cap_seen = True
        if SKIP_CAPTURE.search(l): skip_line = True; ev.append("SKIP_CAPTURE: " + l[:200])
        m = DRAFT_FUSED.search(l)
        if m: draft_names.extend(x.strip() for x in m.group(1).split(",") if x.strip()); ev.append("DRAFT_FUSED: " + l[:220])
        m = RUNNING.search(l)
        if m: max_running = max(max_running, int(m.group(1)))
        m = HSA_QUEUE.search(l)
        if m: hsa_ids.append(m.group(1))
        if ready_idx is None and (READY.search(l) or ACCESS.search(l)): ready_idx = i
        if RES_ERR.search(l) and res_err_first is None: res_err_first = l[:200]; res_idx = i; cap_before_res = cap_seen
        m = STATS.search(l)
        if m: ticks.append({"ts": tuple(int(x) for x in m.groups()[:5]), "prompt": float(m.group(6)), "gen": float(m.group(7)), "running": int(m.group(8)), "drafted": None})
        m = SPECM.search(l)
        if m and ticks and ticks[-1]["drafted"] is None and abs(_sec(tuple(int(x) for x in m.groups()[:5])) - _sec(ticks[-1]["ts"])) <= 1: ticks[-1]["drafted"] = int(m.group(6))
        if NDA.search(l) and nda_line is None: nda_line = l
        m = SEL_A.search(l)
        if m: sel.append(("explicit-flag", m.group(1))); ev.append("SEL(A): " + l[:260])
        m = SEL_B.search(l)
        if m: sel.append(("auto", m.group(1))); ev.append("SEL(B): " + l[:260])
        m = SEL_C.search(l)
        if m: sel.append(("auto-override", m.group(2))); ev.append("SEL(C): " + l[:260])
        m = PIN_D.search(l)
        if m: pins.append(m.group(1)); ev.append("PIN(D): " + l[:260])
        m = REFUSE_F.search(l)
        if m: refusals.append(m.group(1)); ev.append("REFUSED(F): " + l[:300])
        if NOVALID.search(l): novalid = True; ev.append("NOVALID: " + l[:300])
        m = FP8V.search(l)
        if m: fp8v.append(m.group(1))
        if BLOCK.search(l): blk.append(re.sub(r"^.*?\] ", "", l)[:200])
        if FIT.search(l): fit = True
        if OTHER_ERR.search(l) and len(other_err) < 3: other_err.append(l[:200])
    # ---- KV dtype
    if not cfg_kv: unp.append("no engine config line ('Initializing a V1 LLM engine') in the log")
    for v in cfg_kv:
        if v is None: unp.append("engine config line without kv_cache_dtype=")
        elif v != a.kv: mism.append("engine config says kv_cache_dtype=%s, intent %s" % (v, a.kv))
    for v in cfg_len:
        if v is None: unp.append("engine config line without max_seq_len=")
        elif v != a.maxlen: mism.append("engine config says max_seq_len=%s, intent %d" % (v, a.maxlen))
    # ---- CUDA graph mode (resolved value in the engine config line; capture lines are the negative evidence)
    for v in cfg_cg:
        if v is None: unp.append("engine config line without a cudagraph_mode")
        elif v != a.cgmode: mism.append("engine config says cudagraph_mode=%s, intent %s" % (v, a.cgmode))
    # ---- speculative decoding: the engine config line shows the method and the depth the engine really runs
    for v in cfg_spec:
        if v is None: unp.append("engine config line without speculative_config=")
        elif a.mtp == "0":
            if v != "None": mism.append("engine config says %s, intent MTP off (speculative_config=None)" % v[:120])
        elif v == "None": mism.append("engine config says speculative_config=None, intent MTP %s" % a.mtp)
        else:
            sm = re.search(r"method='([^']*)'", v); sn = re.search(r"num_spec_tokens=(\d+)", v)
            if not sm or not sn: unp.append("engine config speculative_config lacks method or num_spec_tokens: %s" % v[:120])
            elif sm.group(1) != "mtp" or sn.group(1) != a.mtp: mism.append("engine config says method=%s num_spec_tokens=%s, intent method=mtp num_spec_tokens=%s" % (sm.group(1), sn.group(1), a.mtp))
    if a.cgmode == "NONE" and cap_lines: mism.append("%d CUDA-graph capture line(s) in a cudagraph_mode NONE run" % cap_lines)
    if a.cgmode != "NONE" and skip_line: mism.append("the 'Skipping encoder and decoder CUDA graph capture' warning is present in a %s run" % a.cgmode)
    # ---- HW queue variable: the container's recorded environment
    cenv = []; hwq_seen = None
    try:
        raw = open(a.container_env, errors="replace").read().strip()
        if not raw: unp.append("container environment file is empty (docker inspect gave nothing): GPU_MAX_HW_QUEUES not proven")
        else:
            cenv = json.loads(raw)
            if not isinstance(cenv, list): raise ValueError("not a JSON list")
            hv = [str(x) for x in cenv if str(x).startswith("GPU_MAX_HW_QUEUES=")]
            if not hv: unp.append("container environment has no GPU_MAX_HW_QUEUES entry")
            elif len(hv) > 1: mism.append("container environment has %d GPU_MAX_HW_QUEUES entries %s (ambiguous)" % (len(hv), hv))
            else:
                hwq_seen = hv[0].split("=", 1)[1]
                if hwq_seen != a.hwq: mism.append("container environment says GPU_MAX_HW_QUEUES=%s, intent %s" % (hwq_seen, a.hwq))
    except Exception as e:
        unp.append("container environment unreadable (%s): GPU_MAX_HW_QUEUES not proven" % str(e)[:120])
    if nda_line is not None:
        m = re.search(r"'kv_cache_dtype': '([^']*)'", nda_line)
        if a.kv == "fp8" and (not m or m.group(1) != "fp8"): mism.append("non-default args lack 'kv_cache_dtype': 'fp8'")
        if a.kv == "auto" and m and m.group(1) != "auto": mism.append("non-default args carry kv_cache_dtype %s for an auto run" % m.group(1))
        nb = re.search(r"'attention_backend': (?:'|<)?(?:AttentionBackendEnum\.)?([A-Z][A-Z0-9_]*)", nda_line)
        if WANT == "ROCM_ATTN" and "'attention_backend'" in nda_line: mism.append("non-default args carry an attention_backend (a --attention-backend flag was given)")
        if WANT == "TRITON_ATTN":
            if not nb: mism.append("non-default args carry no attention_backend although --attention-backend TRITON_ATTN is intended")
            elif nb.group(1) != "TRITON_ATTN": mism.append("non-default args carry attention_backend %s, intent TRITON_ATTN" % nb.group(1))
    if a.kv == "auto" and fp8v: mism.append("a 'Using %s data type to store kv cache' line is present in a 16-bit (auto) run" % fp8v[0])
    # ---- attention backend
    if refusals: mism.append("startup refusal: Selected backend ... is not valid for this configuration. Reason: %s" % refusals[0])
    if novalid: mism.append("startup refusal: No valid attention backend found")
    for p in pins: mism.append("the env pin line is present: backend pinned to %s (VLLM_USE_RDNA2_FA=1 defeats auto-selection)" % p)
    for how, b in sel:
        if how == "explicit-flag" and WANT == "ROCM_ATTN": mism.append("an explicit --attention-backend selection line is present (%s)" % b)
        if how != "explicit-flag" and WANT == "TRITON_ATTN": mism.append("an auto-selection line (%s) is present although the explicit flag --attention-backend TRITON_ATTN is intended" % b)
        if b != WANT: mism.append("a selection line names %s, intent %s" % (b, WANT))
    if not sel and not refusals and not novalid: unp.append("no attention-backend selection line (A/B/C) in the log")
    # ---- draft head backend (MTP only): indirect evidence from the speculator line, see the header; findings go to UNPROVEN on purpose
    draft_ev = "not applicable (MTP off)"
    if a.mtp == "2":
        if WANT == "ROCM_ATTN":
            if not draft_names: unp.append("MTP 2 on ROCM_ATTN but no 'Fused multi-step draft decode is not supported by attention backend(s)' line: the draft head's backend is not evidenced"); draft_ev = "none (expected a line naming ROCM_ATTN)"
            elif set(draft_names) != {"ROCM_ATTN"}: unp.append("the speculator line names %s for the draft head, intent ROCM_ATTN" % ",".join(sorted(set(draft_names)))); draft_ev = "names " + ",".join(sorted(set(draft_names)))
            else: draft_ev = "line names ROCM_ATTN (consistent)"
        else:
            if draft_names: unp.append("positive evidence that the draft head is NOT on TRITON_ATTN: the speculator line names %s as lacking fused draft decode" % ",".join(sorted(set(draft_names)))); draft_ev = "names " + ",".join(sorted(set(draft_names)))
            else: draft_ev = "no 'not supported' line (INDIRECT evidence only: consistent with the draft head on TRITON_ATTN, which supports fused draft decode; a log that ends before the speculator is set up has no such line either)"
    # ---- batch of four (only when the cell completed and the caller says so)
    b4 = "not required (the cell did not complete)"
    if a.need_batch4:
        if not a.batch4_rows: b4_ok, b4_txt = False, "no per-stream rows file was given (--batch4-rows): the cell client's own timestamps are required"
        else: b4_ok, b4_txt = batch4_proof(a.batch4_rows, ticks)
        b4 = ("PROVEN (%s)" if b4_ok else "UNPROVEN (%s)") % b4_txt
        if not b4_ok: unp.append("the batch-of-four cell completed but four requests decoding together with the draft head active is not proven from the run's own logs: %s" % b4_txt)
    # ---- launch line: negative evidence only, never proof
    if a.launch:
        try:
            lt = open(a.launch, errors="replace").read()
            if WANT == "ROCM_ATTN" and "--attention-backend" in lt: mism.append("the recorded launch line carries --attention-backend")
            if WANT == "TRITON_ATTN" and not re.search(r"--attention-backend\s+TRITON_ATTN(\s|$)", lt): mism.append("the recorded launch line lacks --attention-backend TRITON_ATTN")
            if not re.search(r"-e GPU_MAX_HW_QUEUES=%s(\s|$)" % a.hwq, lt): mism.append("the recorded launch line lacks -e GPU_MAX_HW_QUEUES=%s" % a.hwq)
            lm = re.search(r'cudagraph_mode\\?"\\?:\\?"([A-Z_]+)', lt)
            if not lm or lm.group(1) != a.cgmode: mism.append("the recorded launch line has cudagraph_mode %s, intent %s" % (lm.group(1) if lm else "none", a.cgmode))
            if (a.mtp == "2") != ("--speculative-config" in lt): mism.append("the recorded launch line %s --speculative-config, intent MTP %s" % ("has" if "--speculative-config" in lt else "lacks", a.mtp))
            if "VLLM_USE_RDNA2_FA=0" not in lt: mism.append("the recorded launch line lacks -e VLLM_USE_RDNA2_FA=0")
            if not re.search(r"--kv-cache-dtype\s+%s(\s|$)" % a.kv, lt): mism.append("the recorded launch line lacks --kv-cache-dtype %s" % a.kv)
        except Exception as e:
            unp.append("launch line unreadable: %s" % e)
    verdict = "MISMATCH" if mism else ("UNPROVEN" if unp else "PASS")
    cls = "backend_refused" if (refusals or novalid) else ("fit" if fit else ("launch_resources" if res_err_first else ("other_error" if other_err else "none")))
    print("ASSERT=%s" % verdict)
    print("ASSERT_REASON=%s" % ("; ".join(mism + unp) if (mism or unp) else "engine config kv_cache_dtype=%s max_seq_len=%d cudagraph_mode=%s, every attention-backend selection line names %s (%d line(s)), container GPU_MAX_HW_QUEUES=%s" % (a.kv, a.maxlen, a.cgmode, WANT, len(sel), hwq_seen)))
    print("INTENT=kv:%s backend:%s maxlen:%d cgmode:%s hwq:%s mtp:%s" % (a.kv, WANT, a.maxlen, a.cgmode, a.hwq, a.mtp))
    print("ENGINE_CGMODE=%s" % (",".join(sorted({str(v) for v in cfg_cg})) if cfg_cg else "none"))
    print("ENGINE_SPEC=%s" % (" | ".join(sorted({str(v) if v is not None else "MISSING" for v in cfg_spec})) if cfg_spec else "none"))
    print("CAPTURE_PROGRESS_LINES=%d" % cap_lines); print("CAPTURE_SKIP_LINE=%s" % ("yes" if skip_line else "no"))
    print("CONTAINER_GPU_MAX_HW_QUEUES=%s" % (hwq_seen if hwq_seen is not None else "none"))
    print("HSA_DUMP_QUEUE_IDS=%s (recorded only; a failure dump names the hardware queue the failing dispatch was on)" % (",".join(sorted(set(hsa_ids))) if hsa_ids else "none"))
    print("DRAFT_BACKEND_EVIDENCE=%s" % draft_ev)
    print("MAX_RUNNING_REQS=%d" % max_running)
    print("BATCH4=%s" % b4)
    phase = "none" if res_idx is None else (("serving-time" if ready_idx < res_idx else "boot-time") if ready_idx is not None else ("boot-time" if (cfg_idx is not None and cfg_idx < res_idx) else "unknown"))
    why = {"none": "no resource error", "serving-time": "server readiness (line %s: 'Application startup complete' or a served request) precedes the first resource error (line %s)" % (None if ready_idx is None else lno[ready_idx], None if res_idx is None else lno[res_idx]),
           "boot-time": "the first resource error (line %s) precedes server readiness (%s)" % (None if res_idx is None else lno[res_idx], "readiness line at %s" % (None if ready_idx is None else lno[ready_idx]) if ready_idx is not None else "the log shows no readiness line, and its engine start line precedes the error"),
           "unknown": "the log has no readiness line and no engine start line before the error: the order against server readiness cannot be established"}[phase]
    print("RES_ERR_PHASE=%s" % phase)
    print("RES_ERR_CONTEXT=%s" % ("none" if not res_err_first else "%s: %s; %s (a temporal fact only, not the failure phase)" % (phase, why, "a capture line precedes it" if cap_before_res else "no capture line precedes it")))
    if res_err_first: print("FIRST_RESOURCE_ERROR_LINE=%s" % res_err_first)
    print("ENGINE_KV_DTYPE=%s" % (",".join(sorted({str(v) for v in cfg_kv})) if cfg_kv else "none"))
    print("ENGINE_MAX_SEQ_LEN=%s" % (",".join(sorted({str(v) for v in cfg_len})) if cfg_len else "none"))
    print("ATTN_BACKENDS_SELECTED=%s" % (",".join(sorted({b for _, b in sel})) if sel else "none"))
    print("ATTN_SELECTION_LINES=%d" % len(sel)); print("PIN_LINE=%s" % ("yes" if pins else "no"))
    print("FP8_VALIDATOR_LINE=%s (corroboration only)" % ("yes (%s)" % fp8v[0] if fp8v else "no"))
    print("STARTUP_CLASS=%s" % cls)
    if other_err: print("FIRST_ERROR_LINE=%s" % other_err[0])
    for b in blk[:8]: print("KV_BLOCK_LINE: %s" % b)
    for e in ev[:12]: print("EVIDENCE: %s" % e)
    return {"PASS": 0, "MISMATCH": 1, "UNPROVEN": 3}[verdict]


if __name__ == "__main__":
    sys.exit(main())
