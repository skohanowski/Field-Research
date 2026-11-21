#!/usr/bin/env python3
"""summarize.py [--root DIR] [--labels L1,L2,...] [--r5 DIR] -- figures per run of the retry night, read-only over the raw rows. FIGURES ONLY: no verdict, no ranking.
Default labels: the sorted vllm-n* folders of the root; a label without a folder is listed as "no run folder"."""
import json, math, os, re, statistics, sys
sys.dont_write_bytecode = True

CELLS = ["single12k_cold", "sample_t0", "batch4_cold", "single40k_cold"]
BASELINE = "vllm-n2-kv16-len49152-nomtp"          # the sample table's baseline when it qualifies (proven config, ok sample)
R5_DEFAULT = "$RESULTS_NIGHT3/vllm-r5-fp8-len49152-nomtp"     # 19 Nov R5, read only


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def f(v, d=2):
    return "n/a" if not num(v) else ("%.*f" % (d, v))


def med(vs):
    vs = [v for v in vs if num(v)]
    return statistics.median(vs) if vs else None


def rng(vs):
    vs = [v for v in vs if num(v)]
    return "n/a" if not vs else "%s (%s to %s, n=%d)" % (f(statistics.median(vs)), f(min(vs)), f(max(vs)), len(vs))


def rows(path):
    out = []
    if not os.path.isfile(path):
        return out
    for l in open(path, errors="replace"):
        l = l.strip()
        if l:
            try:
                out.append(json.loads(l))
            except Exception:
                out.append({"status": "unparseable line"})
    return out


def pps(r):
    return (r.get("timings") or {}).get("prompt_per_second")


def derived_pps(r):
    """vLLM sends no timings.prompt_per_second: (usage.prompt_tokens - cached_tokens) / ttft_s. Includes queueing and the step that produces the first token, so it is a lower bound of the prefill rate."""
    u = r.get("usage") or {}
    p = u.get("prompt_tokens", r.get("prompt_tokens_usage")); c = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or r.get("cached_tokens") or 0; t = r.get("ttft_s")
    return (p - c) / t if num(p) and num(c) and num(t) and t > 0 else None


def kv_pairs(txt):
    out = {}
    for l in (txt or "").splitlines():
        if "=" in l and not l.startswith(("EVIDENCE", "KV_BLOCK_LINE")):
            k, v = l.split("=", 1); out.setdefault(k, v)
    return out


def mtp_acceptance(d, mtp0):
    if mtp0: return "MTP absent by design (speculative_config=None expected; see status.txt)"
    log = readtxt(os.path.join(d, "server.log"))
    if log is None: return "n/a (no server.log)"
    dr = ac = n = 0
    for l in log.splitlines():
        if "SpecDecoding metrics" in l:
            a = re.search(r"Accepted: (\d+) tokens", l); b = re.search(r"Drafted: (\d+) tokens", l)
            if a and b: ac += int(a.group(1)); dr += int(b.group(1)); n += 1
    return "accepted %d / drafted %d = %s (sum of %d SpecDecoding lines in the server log; includes the warm-up, the cells run in this folder (%s) and the sample request; runs with different cell lists are NOT comparable on this figure)" % (ac, dr, ("%.1f%%" % (100.0 * ac / dr)) if dr else "n/a", n, ", ".join(sorted(os.listdir(os.path.join(d, "cells")))) if os.path.isdir(os.path.join(d, "cells")) else "none")


def readtxt(p):
    try:
        return open(p, errors="replace").read()
    except Exception:
        return None


def run_summary(root, label):
    d = os.path.join(root, label); print("=" * 100); print("RUN %s" % label)
    if not os.path.isdir(d):
        print("  no run folder"); return
    st = readtxt(os.path.join(d, "status.txt")); print("  status.txt: %s" % ("absent (absent means failed)" if st is None else " | ".join(x for x in st.strip().splitlines()[:2])))
    for fn in ("batch.txt", "vllm_config.txt"):
        t = readtxt(os.path.join(d, fn))
        if t: print("  %s: %s" % (fn, t.strip()))
    ke = readtxt(os.path.join(d, "kernel_events.txt"))
    print("  kernel GPU events: %s" % ("not captured" if ke is None else "%d line(s)" % sum(1 for l in ke.splitlines() if l and not l.startswith("#"))))
    ca = readtxt(os.path.join(d, "config_assert.txt")); cfg = kv_pairs(ca)
    if ca is None: print("  configuration proof: config_assert.txt ABSENT (not proven)")
    elif "ASSERT" not in cfg: print("  configuration proof: %s" % ca.strip()[:200])
    else:
        print("  configuration proof: %s | intent %s | engine kv_cache_dtype=%s max_seq_len=%s cudagraph_mode=%s | attention backend(s) selected in the log: %s (%s line(s)), env pin line: %s | container GPU_MAX_HW_QUEUES=%s (proves it was handed to the container, not that the runtime used it) | %s" % (
            cfg.get("ASSERT"), cfg.get("INTENT"), cfg.get("ENGINE_KV_DTYPE"), cfg.get("ENGINE_MAX_SEQ_LEN"), cfg.get("ENGINE_CGMODE"), cfg.get("ATTN_BACKENDS_SELECTED"), cfg.get("ATTN_SELECTION_LINES"), cfg.get("PIN_LINE"), cfg.get("CONTAINER_GPU_MAX_HW_QUEUES"), cfg.get("ASSERT_REASON", "")[:300]))
        print("  graph capture lines in the log: %s (skip warning: %s) | draft head: %s | startup class: %s%s | hardware queue ids in a failure dump: %s | scheduler: max %s | batch of four: %s" % (
            cfg.get("CAPTURE_PROGRESS_LINES"), cfg.get("CAPTURE_SKIP_LINE"), cfg.get("DRAFT_BACKEND_EVIDENCE", "n/a")[:160], cfg.get("STARTUP_CLASS"), (" (" + cfg.get("RES_ERR_CONTEXT", "") + ")") if cfg.get("STARTUP_CLASS") == "launch_resources" else "", (cfg.get("HSA_DUMP_QUEUE_IDS") or "n/a").split(" ")[0], cfg.get("MAX_RUNNING_REQS"), cfg.get("BATCH4")))
    rc_ = readtxt(os.path.join(d, "recipe.txt")); print("  recipe: %s" % (rc_.strip() if rc_ else "n/a (none for this label, or the run never started)"))
    wj = readtxt(os.path.join(d, "warmup.json")); wd = os.path.isfile(os.path.join(d, "warmup.done"))
    try:
        wc = json.loads(wj)["choices"][0]["message"]; fr = "ok (warm-up content %r)" % (str(wc.get("content"))[:60],)
    except Exception:
        fr = ("FAILED: warmup.done exists but warmup.json holds no usable reply (%s)" % ((wj or "").strip()[:120] or "empty")) if wd else "no warm-up reply (the server never became healthy, or the run ended before the warm-up)"
    print("  first request (warm-up, the first real request after the boot): %s" % fr)
    ml = readtxt(os.path.join(d, "memory_lines.txt")) or ""
    for l in ml.splitlines():
        if any(k in l for k in ("Available KV cache memory", "GPU KV cache size", "Setting attention block size", "estimated maximum model length")): print("  server log: " + l.split("] ", 1)[-1][:260])
    fit = readtxt(os.path.join(d, "FIT_FAILURE"))
    if fit: print("  FIT FAILURE (a recorded result, not a harness failure; configuration %s): %s" % ("PROVEN" if cfg.get("ASSERT") == "PASS" else "NOT PROVEN", fit.strip()[:300]))
    vc = readtxt(os.path.join(d, "vllm_config.txt")) or ""
    print("  MTP acceptance: %s" % mtp_acceptance(d, "mtp=0" in vc))
    notes = readtxt(os.path.join(d, "run_notes.md")) or ""
    for l in notes.splitlines():
        if l.startswith("- VRAM used") or l.startswith("- GTT used") or l.startswith("memory record:"): print("  " + l.lstrip("- "))
    for cell in CELLS:
        rs = rows(os.path.join(d, "cells", cell, "bench.jsonl"))
        if not rs:
            continue
        print("  -- %s: %d row(s)" % (cell, len(rs)))
        bad = [r for r in rs if r.get("status") != "ok"]
        if cell in ("single12k_cold", "single40k_cold"):
            sel = [r for r in rs if r.get("status") == "ok"]
            print("     first token s  %s" % rng([r.get("ttft_s") for r in sel]))
            print("     decode t/s     %s" % rng([r.get("decode_tps") for r in sel]))
            print("     prefill t/s    %s" % rng([pps(r) for r in sel]))
            if not any(num(pps(r)) for r in sel):
                print("     prefill t/s (DERIVED: (prompt tokens - cached tokens) / first-token time, lower bound; the server reports none)  %s" % rng([derived_pps(r) for r in sel]))
        elif cell == "batch4_cold":
            seeds = sorted({r.get("seed") for r in rs})
            for s in seeds:
                sel = sorted([r for r in rs if r.get("seed") == s and r.get("status") == "ok"], key=lambda r: r.get("stream", 0))
                print("     seed %s: aggregate %s t/s | first token per stream %s | decode per stream %s | call wall %s s" % (s, f(med([r.get("run_agg_tps") for r in sel])), [f(r.get("ttft_s"), 1) for r in sel], [f(r.get("decode_tps"), 1) for r in sel], f(med([r.get("run_wall_s") for r in sel]), 1)))
            allok = [r for r in rs if r.get("status") == "ok"]
            print("     pooled first token s %s ; pooled per-call aggregate %s" % (rng([r.get("ttft_s") for r in allok]), rng([r.get("run_agg_tps") for r in allok if r.get("stream") == 0])))
        elif cell == "sample_t0":
            for r in rs:
                of = os.path.join(d, "cells", cell, r.get("output_file") or "none")
                tx = readtxt(of)
                print("     seed %s [%s]: %s completion tokens, finish %s, first token %s s, total %s s | prompt sha256 %s | output sha256 %s | output file %s%s" % (
                    r.get("seed"), r.get("status"), r.get("completion_tokens"), r.get("finish_reason"), f(r.get("ttft_s")), f(r.get("total_s"), 1), str(r.get("prompt_sha256"))[:16], str(r.get("output_sha256"))[:16], r.get("output_file"), "" if tx is not None else " (MISSING)"))
                if tx: print("     output starts: %r" % tx[:140])
        if bad:
            print("     rows not ok: %s" % "; ".join("seed %s stream %s %s %s" % (r.get("seed"), r.get("stream"), r.get("status"), str(r.get("error", ""))[:120]) for r in bad))


def intent_of(cfg):
    """the INTENT line of config_assert.txt as a dict (kv, backend, maxlen, cgmode, hwq, mtp); the retry-night checker writes all six"""
    out = {}
    for tok in (cfg.get("INTENT") or "").split():
        if ":" in tok:
            k, v = tok.split(":", 1); out[k] = v
    return out


def proven_cfg(cfg):
    """what the LOG (and the container environment) proved, not what the launch line asked for"""
    it = intent_of(cfg)
    return {"kv": cfg.get("ENGINE_KV_DTYPE", it.get("kv")), "backend": cfg.get("ATTN_BACKENDS_SELECTED", it.get("backend")), "maxlen": cfg.get("ENGINE_MAX_SEQ_LEN", it.get("maxlen")),
            "cgmode": cfg.get("ENGINE_CGMODE", it.get("cgmode")), "hwq": cfg.get("CONTAINER_GPU_MAX_HW_QUEUES", it.get("hwq")), "mtp": it.get("mtp")}


def sample_table(root, labels):
    """temperature-0 samples side by side; exact-match flags and the common-prefix length against the baseline (N2 when it qualifies, else the first run that qualifies); only runs with ASSERT=PASS and a status other than failed are tabled; the values in the table are what the log proved (engine kv dtype, graph mode, backend, container queue variable); the configuration differences are printed so nothing reads as like-for-like when it is not."""
    items = []; unproven = []
    for l in labels:
        d = os.path.join(root, l); rs = [r for r in rows(os.path.join(d, "cells", "sample_t0", "bench.jsonl")) if r.get("status") == "ok"]
        if not rs: continue
        r = rs[0]; tx = readtxt(os.path.join(d, "cells", "sample_t0", r.get("output_file") or "none"))
        cfg = kv_pairs(readtxt(os.path.join(d, "config_assert.txt"))); st = (readtxt(os.path.join(d, "status.txt")) or "status: absent").splitlines()[0].replace("status:", "").strip()
        if cfg.get("ASSERT") != "PASS" or st == "failed" or st == "absent":
            unproven.append((l, st, cfg.get("ASSERT", "ABSENT"))); continue
        items.append((l, r, proven_cfg(cfg), tx))
    bi = next((i for i, it in enumerate(items) if it[0] == BASELINE), 0)
    if items: items.insert(0, items.pop(bi))
    print("=" * 100); print("TEMPERATURE-0 OUTPUT SAMPLES (figures only; fixed prompt, greedy; NO verdict). Exact match and common prefix are against %s." % (items[0][0] if items else "n/a"))
    for l, st, pr in unproven: print("  %-34s NOT COMPARABLE: status %s, configuration proof %s (the log did not prove the intended configuration, or the run failed); left out of the table and never used as the baseline" % (l, st, pr))
    if not items: print("  no run with a PASS configuration proof has an ok sample row"); return
    b = items[0]
    for l, r, vc, tx in sorted(items, key=lambda it: labels.index(it[0]) if it[0] in labels else 99):
        diffs = [k for k in ("kv", "backend", "maxlen", "cgmode", "hwq", "mtp") if vc.get(k) != b[2].get(k)]
        same_prompt = r.get("prompt_sha256") == b[1].get("prompt_sha256")
        cp = None
        if tx is not None and b[3] is not None:
            cp = next((i for i, (x, y) in enumerate(zip(tx, b[3])) if x != y), min(len(tx), len(b[3])))
        print("  %-34s kv=%-5s backend=%s maxlen=%-6s cgmode=%s hwq=%s mtp=%s | prompt sha %s%s | %s tokens | output sha %s | identical to %s: %s | common prefix %s of %s/%s chars | differs from %s in: %s" % (
            l, vc.get("kv"), vc.get("backend"), vc.get("maxlen"), vc.get("cgmode"), vc.get("hwq"), vc.get("mtp"), str(r.get("prompt_sha256"))[:12], "" if same_prompt else " (PROMPT DIFFERS: not comparable)", r.get("completion_tokens"), str(r.get("output_sha256"))[:16], b[0],
            "yes" if r.get("output_sha256") == b[1].get("output_sha256") else "no", cp if cp is not None else "n/a", len(tx) if tx is not None else "?", len(b[3]) if b[3] is not None else "?", b[0], ", ".join(diffs) if diffs else "nothing (same proven kv dtype, backend, max-model-len, graph mode, queue variable, MTP)"))
    print("  Notes: the baseline is N2 (16-bit, MTP off, ROCM_ATTN) because 19 Nov R1 failed at boot and no 16-bit MTP sample exists; every other run differs from it in the keys listed on its line (MTP at least), so a text difference there is NOT a pure effect of one setting. Greedy text can also differ between runs with and without speculative decoding for numerical reasons alone. The RDNA_ATTN reference run saved no output text.")


def first_median(rs, key):
    return med([r.get(key) for r in rs if r.get("status") == "ok"])


def block_size_of(d):
    for fn in ("memory_lines.txt", "server.log"):
        for l in (readtxt(os.path.join(d, fn)) or "").splitlines():
            if "Setting attention block size to" in l:
                import re
                m = re.search(r"Setting attention block size to (\d+) tokens", l)
                if m: return int(m.group(1))
    return None


def kv_tokens_of(d):
    import re
    for fn in ("memory_lines.txt", "server.log"):
        for l in (readtxt(os.path.join(d, fn)) or "").splitlines():
            m = re.search(r"GPU KV cache size: ([\d,]+) tokens", l)
            if m: return int(m.group(1).replace(",", ""))
    return None


def n2_vs_r5(root, r5):
    """N2 (16-bit, MTP off, 49152, ROCM_ATTN) against 19 Nov R5 (fp8, same otherwise). FIGURES ONLY. The two launch lines differ in --kv-cache-dtype only, but the attention block size is DERIVED from the KV dtype (interface.py:940-1020), so the effective configurations differ in the block size and the KV capacity as well."""
    print("=" * 100); print("N2 VERSUS 19 NOV R5 (figures only; R5 is read from %s)" % r5)
    d2 = os.path.join(root, BASELINE)
    if not os.path.isdir(d2) or not os.path.isdir(r5): print("  not available (N2 folder or R5 folder missing)"); return
    cfg2 = kv_pairs(readtxt(os.path.join(d2, "config_assert.txt"))); st2 = (readtxt(os.path.join(d2, "status.txt")) or "status: absent").splitlines()[0].replace("status:", "").strip()
    cfg5 = kv_pairs(readtxt(os.path.join(r5, "config_assert.txt")))
    print("  N2: status %s, configuration proof %s | R5: configuration proof %s" % (st2, cfg2.get("ASSERT", "ABSENT"), cfg5.get("ASSERT", "ABSENT")))
    if cfg2.get("ASSERT") != "PASS" or cfg5.get("ASSERT") != "PASS":
        print("  NOT COMPARABLE: at least one of the two runs has no PASS configuration proof"); return
    for name, d, kv in (("R5 (19 Nov, fp8)", r5, "fp8"), ("N2 (16-bit)", d2, "auto")):
        rs = rows(os.path.join(d, "cells", "single12k_cold", "bench.jsonl")); sm = [r for r in rows(os.path.join(d, "cells", "sample_t0", "bench.jsonl")) if r.get("status") == "ok"]
        print("  %-18s kv dtype %-4s | attention block size %s tokens | GPU KV cache size %s tokens | single12k_cold: first token %s s, decode %s t/s (n=%d ok) | sample output sha %s" % (
            name, kv, block_size_of(d), kv_tokens_of(d), f(first_median(rs, "ttft_s")), f(first_median(rs, "decode_tps")), sum(1 for r in rs if r.get("status") == "ok"), str(sm[0].get("output_sha256"))[:16] if sm else "n/a"))
    print("  CAVEAT: the launch lines of N2 and R5 differ in --kv-cache-dtype only, but the attention block size is derived from the KV dtype (hybrid model: block size follows the mamba page size), and the KV capacity in tokens follows from both. The EFFECTIVE configurations therefore differ in the KV dtype AND the block size (and capacity), so any difference above is NOT attributable to fp8 alone.")


def main():
    a = sys.argv[1:]; root = os.path.dirname(os.path.abspath(__file__)); labels = None; r5 = R5_DEFAULT
    while a:
        k = a.pop(0)
        if k == "--root": root = a.pop(0)
        elif k == "--labels": labels = a.pop(0).split(",")
        elif k == "--r5": r5 = a.pop(0)
        else: print("usage: summarize.py [--root DIR] [--labels L1,L2] [--r5 DIR]"); return 2
    if labels is None: labels = sorted(d for d in os.listdir(root) if d.startswith("vllm-n") and os.path.isdir(os.path.join(root, d)))
    print("fp8 KV-cache RETRY night: figures per run (read-only over the raw rows; NO verdict is drawn here)"); print("root: %s" % root)
    print("Like-for-like rules: N1 and N3 differ from 19 Nov R1 (which failed at boot, so nothing to compare) in ONE launch setting each (cudagraph_mode NONE / GPU_MAX_HW_QUEUES 1); N4 differs from R1 in the backend flag AND the KV dtype; N2 differs from 19 Nov R5 in the KV dtype AND the derived attention block size (see the N2 versus R5 block: NOT fp8 alone); N5 differs from N3 or N1 by the KV dtype (and the block size follows from it); N6 differs from N5 or N4 by max-model-len and the extra cell. N5 against N2 or 19 Nov R5 and N4 against R5 are NOT one-variable comparisons (N5 also differs in recipe, max length and block size; N4 in backend, MTP, length and block size). One launch per setting: no noise estimate.")
    for l in labels: run_summary(root, l)
    sample_table(root, labels)
    if BASELINE in labels: n2_vs_r5(root, r5)
    return 0


sys.exit(main())
