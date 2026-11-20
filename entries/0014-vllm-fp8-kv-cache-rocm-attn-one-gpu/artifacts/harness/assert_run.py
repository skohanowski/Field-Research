#!/usr/bin/env python3
"""assert_run.py -- proves from a vLLM server log which attention backend and which KV-cache dtype were ACTUALLY in effect (never from the launch line).
usage: python3 -I -B assert_run.py --log FILE --kv auto|fp8 --maxlen N [--launch docker_cmd.txt]
Verdict (stdout line ASSERT=..., exit code): PASS 0 | MISMATCH 1 (positive evidence against the intent) | UNPROVEN 3 (required evidence absent) | cannot read the log 2 (reported as UNPROVEN). Anything but PASS is a failed assertion for the run (fail closed).
The intent is fixed by this matrix: attention backend ROCM_ATTN (auto-selected, no --attention-backend flag), KV dtype as given, max_seq_len as given.
Evidence lines (message texts from the extracted source of vLLM 0.31.0+rdna; the logger prefix "[file.py:N]" is NOT matched because the line numbers differ between builds):
  engine config  core.py "Initializing a V1 LLM engine (...) with config: ... max_seq_len=N ... kv_cache_dtype=X ..."   (seen in the reference docker_boot.log: kv_cache_dtype=auto, max_seq_len=12800)  -> effective KV dtype and length
  non-default args api_utils.py "non-default args: {... 'kv_cache_dtype': 'fp8' ... 'attention_backend': ...}"          (seen in the reference: 'attention_backend': 'RDNA_ATTN') -> must NOT contain attention_backend; fp8 must agree
  A  rocm.py:766-768 "Using %s backend (selected via --attention-backend)."                       explicit flag: not allowed in this matrix (seen in the reference)
  B  rocm.py:863-866  "Using %s backend out of potential backends: [...]."                         auto-selection, no incompatible backend (source-derived, not yet observed)
  C  rocm.py:852-858  "Found incompatible backend(s) [...] with <type>. Overriding with %s out of potential backends: [...]."   auto-selection after rejecting some backend (source-derived, not yet observed)
  D  rocm.py:1145-1149  "VLLM_USE_RDNA2_FA=1: pinning the attention backend to RDNA_ATTN (FA-RDNA2)."  the env pin that defeats auto-selection (source-derived)
  F  rocm.py:786-789  "ValueError: Selected backend AttentionBackendEnum.X is not valid for this configuration. Reason: [...]"   startup refusal (source-derived)
  cache.py:357-364 "Using fp8 data type to store kv cache. ..."  corroboration only (recorded, not gating)
"""
import argparse, re, sys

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
WANT = "ROCM_ATTN"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True); ap.add_argument("--kv", required=True, choices=["auto", "fp8"])
    ap.add_argument("--maxlen", required=True, type=int); ap.add_argument("--launch", default=None)
    a = ap.parse_args()
    try:
        lines = open(a.log, errors="replace").read().splitlines()
    except Exception as e:
        print("ASSERT=UNPROVEN"); print("ASSERT_REASON=log unreadable: %s" % e); return 2
    if not any(l.strip() for l in lines):
        print("ASSERT=UNPROVEN"); print("ASSERT_REASON=log is empty"); return 2
    mism, unp, ev = [], [], []
    cfg_kv, cfg_len, sel, pins, refusals = [], [], [], [], []
    nda_line = None; fp8v = []; blk = []; fit = False; novalid = False; other_err = []
    for l in lines:
        if CFG.search(l):
            k = re.search(r"\bkv_cache_dtype=([A-Za-z0-9_]+)", l); m = re.search(r"\bmax_seq_len=(\d+)", l)
            cfg_kv.append(k.group(1) if k else None); cfg_len.append(int(m.group(1)) if m else None); ev.append("CFG: " + l[:60] + " ... kv_cache_dtype=%s max_seq_len=%s" % (k.group(1) if k else "?", m.group(1) if m else "?"))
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
    if nda_line is not None:
        m = re.search(r"'kv_cache_dtype': '([^']*)'", nda_line)
        if a.kv == "fp8" and (not m or m.group(1) != "fp8"): mism.append("non-default args lack 'kv_cache_dtype': 'fp8'")
        if a.kv == "auto" and m and m.group(1) != "auto": mism.append("non-default args carry kv_cache_dtype %s for an auto run" % m.group(1))
        if "'attention_backend'" in nda_line: mism.append("non-default args carry an attention_backend (a --attention-backend flag was given)")
    if a.kv == "auto" and fp8v: mism.append("a 'Using %s data type to store kv cache' line is present in a 16-bit (auto) run" % fp8v[0])
    # ---- attention backend
    if refusals: mism.append("startup refusal: Selected backend ... is not valid for this configuration. Reason: %s" % refusals[0])
    if novalid: mism.append("startup refusal: No valid attention backend found")
    for p in pins: mism.append("the env pin line is present: backend pinned to %s (VLLM_USE_RDNA2_FA=1 defeats auto-selection)" % p)
    for how, b in sel:
        if how == "explicit-flag": mism.append("an explicit --attention-backend selection line is present (%s)" % b)
        if b != WANT: mism.append("a selection line names %s, intent %s" % (b, WANT))
    if not sel and not refusals and not novalid: unp.append("no attention-backend selection line (A/B/C) in the log")
    # ---- launch line: negative evidence only, never proof
    if a.launch:
        try:
            lt = open(a.launch, errors="replace").read()
            if "--attention-backend" in lt: mism.append("the recorded launch line carries --attention-backend")
            if "VLLM_USE_RDNA2_FA=0" not in lt: mism.append("the recorded launch line lacks -e VLLM_USE_RDNA2_FA=0")
            if not re.search(r"--kv-cache-dtype\s+%s(\s|$)" % a.kv, lt): mism.append("the recorded launch line lacks --kv-cache-dtype %s" % a.kv)
        except Exception as e:
            unp.append("launch line unreadable: %s" % e)
    verdict = "MISMATCH" if mism else ("UNPROVEN" if unp else "PASS")
    cls = "backend_refused" if (refusals or novalid) else ("fit" if fit else ("other_error" if other_err else "none"))
    print("ASSERT=%s" % verdict)
    print("ASSERT_REASON=%s" % ("; ".join(mism + unp) if (mism or unp) else "engine config kv_cache_dtype=%s max_seq_len=%d and every attention-backend selection line names %s (%d line(s))" % (a.kv, a.maxlen, WANT, len(sel))))
    print("INTENT=kv:%s backend:%s maxlen:%d" % (a.kv, WANT, a.maxlen))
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
