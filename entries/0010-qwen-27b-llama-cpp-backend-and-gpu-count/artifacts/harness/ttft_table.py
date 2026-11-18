#!/usr/bin/env python3
"""ttft_table.py -- cold and warm TTFT per run and cell, read-only over the raw bench_conc.py rows.

usage:  python3 -I ttft_table.py [--root DIR]                 all run folders under DIR (default: the folder this script is in)
        python3 -I ttft_table.py --file ROWS.jsonl --kind cold|warm|exact [--engine llama|vllm]    one legacy rows file (read-only check)
        python3 -I ttft_table.py --selftest

Rows live in <root>/<label>/cells/<cell>/bench.jsonl. Selection (overnight plan section 1.1):
  cold cells  (single12k_cold, x4_cold)   seeds 0, 1, 2
  warm cells  (single12k_warm, x4_warm)   seeds 1, 2, 3 -- seed 0 is the cache-priming call and is excluded BY SEED NUMBER (the row flag `primer` is True for every row of
                                          a call, so it cannot be used)
  single12k_exact_repeat                  warm seed 3 re-sent on the same instance (whole prompt cached): NOT comparable with the seed 1-3 warm cell
A warm row is flagged WARM CONDITION NOT MET when its cache reuse is 0 (llama.cpp: cache_n; vLLM: cached_tokens) and WARM CONDITION UNKNOWN when the field is absent;
flagged rows are listed but left out of the statistics. Only rows with status 'ok' and a numeric ttft_s are used. Where nothing is left the output says "no data", never a number.
x4 cells: per stream (0..3) median/min/max over the selected seeds, plus the pooled median over all selected stream rows. Nothing is written anywhere except stdout.
"""
import json, math, os, statistics, sys

ORDER = ["v27-1gpu", "v27-1gpu-nomtp", "v27-2gpu", "v27-2gpu-nomtp", "h27-1gpu", "vllm-27b-tp2", "h27-2gpu", "fn-vulkan-mtp", "fn-hip-mtp"]
CELLS = [  # (cell, kind, seeds or None for all)
    ("single12k_cold", "cold", {0, 1, 2}),
    ("single12k_warm", "warm", {1, 2, 3}),
    ("single12k_exact_repeat", "exact", None),
    ("x4_cold", "cold", {0, 1, 2}),
    ("x4_warm", "warm", {1, 2, 3}),
]
NODATA = "no data"
# cells that are deliberately not part of a run (Flash-Next MTP runs: the four cells of the 2026-11-09/10 matrix runs only)
NOT_PLANNED = {"fn-vulkan-mtp": {"single12k_exact_repeat"}, "fn-hip-mtp": {"single12k_exact_repeat"}}


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def load_rows(path):
    """-> (rows, problems). Unparseable lines are counted, not guessed."""
    rows, bad = [], 0
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                except Exception:
                    bad += 1
                    continue
                if isinstance(d, dict):
                    rows.append(d)
                else:
                    bad += 1
    except OSError:
        return None, 0
    return rows, bad


def reuse_of(row, engine):
    """cache reuse in tokens for a warm row; None if the engine's field is absent."""
    first, second = ("cached_tokens", "cache_n") if engine == "vllm" else ("cache_n", "cached_tokens")
    for k in (first, second):
        v = row.get(k)
        if num(v):
            return v
    return None


def select(kind, seeds, rows, engine):
    """-> (used, flagged, excluded) ; excluded = list of (row, reason)."""
    used, flagged, excluded = [], [], []
    for r in rows:
        if seeds is not None and r.get("seed") not in seeds:
            excluded.append((r, "seed %s not in %s" % (r.get("seed"), sorted(seeds))))
            continue
        if r.get("status") != "ok":
            excluded.append((r, "status=%s" % r.get("status")))
            continue
        if not num(r.get("ttft_s")):
            excluded.append((r, "ttft_s missing"))
            continue
        if kind in ("warm", "exact"):
            ru = reuse_of(r, engine)
            if ru is None:
                flagged.append((r, "WARM CONDITION UNKNOWN (no cache field)"))
                continue
            if ru == 0:
                flagged.append((r, "WARM CONDITION NOT MET (reuse 0)"))
                continue
        used.append(r)
    return used, flagged, excluded


def stat(vals):
    vals = [v for v in vals if num(v)]
    if not vals:
        return None
    return {"n": len(vals), "med": statistics.median(vals), "min": min(vals), "max": max(vals)}


def fmt(s):
    return NODATA if s is None else "med %.3f  min %.3f  max %.3f  (n=%d)" % (s["med"], s["min"], s["max"], s["n"])


def fnum(v, spec="%.3f"):
    return spec % v if num(v) else NODATA


def cell_report(cell, kind, seeds, rows, bad, engine):
    out = []
    head = "  cell %-24s %s" % (cell, {"cold": "cold: seeds 0,1,2", "warm": "warm: seeds 1,2,3 (seed 0 primer excluded by number)",
                                         "exact": "exact repeat of warm seed 3 (NOT comparable with the seed 1-3 warm cell)"}[kind])
    out.append(head)
    if rows is None:
        out.append("    %s (rows file missing)" % NODATA)
        return out
    if bad:
        out.append("    WARNING: %d unparseable line(s) in the rows file" % bad)
    used, flagged, excluded = select(kind, seeds, rows, engine)
    for r, why in excluded:
        if r.get("seed") is not None and seeds is not None and r.get("seed") not in seeds:
            continue  # the primer / out-of-set seeds are expected exclusions, not worth a line
        out.append("    excluded: seed %s stream %s: %s" % (r.get("seed"), r.get("stream"), why))
    for r, why in flagged:
        out.append("    FLAGGED (left out of stats): seed %s stream %s ttft_s=%s cache_n=%s cached_tokens=%s -> %s" % (
            r.get("seed"), r.get("stream"), fnum(r.get("ttft_s")), r.get("cache_n"), r.get("cached_tokens"), why))
    if not used:
        out.append("    %s (%s)" % (NODATA, "no usable rows" if rows else "rows file empty"))
        return out
    streams = sorted({r.get("stream", 0) for r in used})
    multi = len(streams) > 1 or any((r.get("conc") or 1) > 1 for r in used)
    groups = [("all", used)] if not multi else [("stream %s" % s, [r for r in used if r.get("stream", 0) == s]) for s in streams]
    for name, g in groups:
        out.append("    %-9s ttft_s         %s" % (name, fmt(stat([r["ttft_s"] for r in g]))))
        out.append("    %-9s ttft_content_s %s" % ("", fmt(stat([r.get("ttft_content_s") for r in g]))))
        out.append("    %-9s prompt_n med %s  prompt_ms med %s  cache reuse med %s" % (
            "", fnum((stat([r.get("prompt_n") for r in g]) or {}).get("med"), "%.0f"),
            fnum((stat([r.get("prompt_ms") for r in g]) or {}).get("med"), "%.0f"),
            fnum((stat([reuse_of(r, engine) for r in g]) or {}).get("med"), "%.0f")))
    if multi:
        out.append("    pooled    ttft_s         p50 %s over %d stream rows" % (fnum(stat([r["ttft_s"] for r in used])["med"]), len(used)))
        out.append("    pooled    ttft_content_s p50 %s" % fnum((stat([r.get("ttft_content_s") for r in used]) or {}).get("med")))
    for r in sorted(used, key=lambda r: (r.get("seed", -1), r.get("stream", 0))):
        out.append("      row seed %s stream %s ttft_s=%s ttft_content_s=%s cache_n=%s cached_tokens=%s prompt_n=%s prompt_ms=%s" % (
            r.get("seed"), r.get("stream"), fnum(r.get("ttft_s")), fnum(r.get("ttft_content_s")), r.get("cache_n"), r.get("cached_tokens"),
            r.get("prompt_n"), fnum(r.get("prompt_ms"), "%.0f")))
    return out


def run_report(root, label):
    d = os.path.join(root, label)
    engine = "vllm" if "vllm" in label else "llama"
    out = ["== %s" % label]
    sp = os.path.join(d, "status.txt")
    if os.path.exists(sp):
        kv = {}
        for line in open(sp):
            if ": " in line:
                k, v = line.rstrip("\n").split(": ", 1)
                kv[k] = v
        st = kv.get("status", "?")
        out.append("   status: %s -- %s" % (st, kv.get("reason", "")))
        if st != "ok":
            out.append("   WARNING: run status is %s; rows below are whatever was recorded before it ended" % st)
    else:
        out.append("   status: NO status.txt -> treat as FAILED")
    for cell, kind, seeds in CELLS:
        rows, bad = load_rows(os.path.join(d, "cells", cell, "bench.jsonl"))
        if rows is None and cell in NOT_PLANNED.get(label, ()):
            out.append("  cell %-24s not planned for this run" % cell)
            continue
        out += cell_report(cell, kind, seeds, rows, bad, engine)
    return out


def selftest():
    def row(seed, stream, ttft, cache=None, cached=None, status="ok", conc=1):
        return {"seed": seed, "stream": stream, "ttft_s": ttft, "ttft_content_s": ttft, "cache_n": cache, "cached_tokens": cached, "status": status, "conc": conc, "prompt_n": 12000, "prompt_ms": 1000.0}
    warm = [row(0, 0, 14.0, 0, 0), row(1, 0, 2.0, 11040, 11040), row(2, 0, 3.0, 11040, 11040), row(3, 0, 4.0, 0, 0)]
    used, flagged, excl = select("warm", {1, 2, 3}, warm, "llama")
    assert [r["seed"] for r in used] == [1, 2], used
    assert [r["seed"] for r, _ in flagged] == [3] and "NOT MET" in flagged[0][1]
    assert [r["seed"] for r, _ in excl] == [0]                      # primer excluded by seed number
    primer_flag = [dict(r, primer=True) for r in warm]               # flag True on every row must not matter
    assert [r["seed"] for r in select("warm", {1, 2, 3}, primer_flag, "llama")[0]] == [1, 2]
    vl = [row(1, 0, 5.0, None, 1000), row(2, 0, 6.0, None, 0), row(3, 0, 7.0, None, None)]
    u, f, _ = select("warm", {1, 2, 3}, vl, "vllm")
    assert [r["seed"] for r in u] == [1] and sorted(r["seed"] for r, _ in f) == [2, 3]
    cold = [row(0, 0, 10.0), row(1, 0, 12.0), row(2, 0, 11.0, status="invalid:x"), row(5, 0, 1.0)]
    u, f, e = select("cold", {0, 1, 2}, cold, "llama")
    assert [r["seed"] for r in u] == [0, 1] and len(e) == 2
    assert stat([]) is None and fmt(None) == NODATA and fnum(None) == NODATA
    assert "no data" in "\n".join(cell_report("x4_cold", "cold", {0, 1, 2}, None, 0, "llama"))
    assert "no data" in "\n".join(cell_report("x4_cold", "cold", {0, 1, 2}, [], 0, "llama"))
    x4 = [row(1, s, 10.0 + s, 11040, 11040, conc=4) for s in range(4)] + [row(2, s, 20.0 + s, 11040, 11040, conc=4) for s in range(4)]
    txt = "\n".join(cell_report("x4_warm", "warm", {1, 2, 3}, x4, 0, "llama"))
    assert "stream 3" in txt and "pooled" in txt and "p50 16.500" in txt, txt
    print("selftest OK")


def main(argv):
    if "--selftest" in argv:
        selftest()
        return 0
    root = os.path.dirname(os.path.abspath(__file__))
    if "--root" in argv:
        root = argv[argv.index("--root") + 1]
    if "--file" in argv:
        path = argv[argv.index("--file") + 1]
        kind = argv[argv.index("--kind") + 1] if "--kind" in argv else "cold"
        engine = argv[argv.index("--engine") + 1] if "--engine" in argv else "llama"
        seeds = {"cold": {0, 1, 2}, "warm": {1, 2, 3}, "exact": None}[kind]
        rows, bad = load_rows(path)
        print("\n".join(["== %s" % path] + cell_report("(file)", kind, seeds, rows, bad, engine)))
        return 0
    labels = [l for l in ORDER if os.path.isdir(os.path.join(root, l))]
    labels += sorted(l for l in os.listdir(root) if os.path.isdir(os.path.join(root, l)) and l not in ORDER and
                     (os.path.isdir(os.path.join(root, l, "cells")) or os.path.exists(os.path.join(root, l, "status.txt"))))
    if not labels:
        print("%s: no run folders under %s" % (NODATA, root))
        return 0
    print("TTFT table (seconds). cold = seeds 0-2; warm = seeds 1-3, primer seed 0 excluded; flagged warm rows excluded from stats.")
    for l in labels:
        print()
        print("\n".join(run_report(root, l)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
