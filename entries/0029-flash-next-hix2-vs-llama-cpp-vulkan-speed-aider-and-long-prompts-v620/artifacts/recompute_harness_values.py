#!/usr/bin/env python3
"""Recompute values of the speed and long runs of entry 0029 that no other file of the entry holds.

Usage: python3 -I recompute_harness_values.py <entry folder>
Reads the per-request rows and snapshot files copied into runs/2026-12-30-hix2-speed/artifacts and
runs/2026-12-30-hix2-long/artifacts, and the 0011 base rows in ../0011-flash-next-mtp-llama-cpp. Writes nothing.
Part 1: prompt_sha256 of each row against the same (seed, stream) row of 0011's vulkan-base-sidecar run.
Part 2 (long run): per arm the banner chunk value, the gtt_check value, the largest KFD evicted_ms of the arm;
llama.cpp KV buffer sizes; per cell the server resident memory after the cell (MiB), the disk read by the server
during the cell (GiB, difference of /proc/PID/io read_bytes before and after) and the change in KFD evicted_ms.
Python standard library only."""
import json, sys
from pathlib import Path

E = Path(sys.argv[1]).resolve()
SP = E / "runs/2026-12-30-hix2-speed/artifacts"
LG = E / "runs/2026-12-30-hix2-long/artifacts"
REF = E.parent / "0011-flash-next-mtp-llama-cpp/runs/2026-11-18-vulkan-base-sidecar/artifacts/cells"


def rows(p):
    return [json.loads(l) for l in open(p) if l.strip()]


print("Part 1: prompt_sha256 equal to 0011's row with the same seed and stream (equal / common rows)")
for arm in "LHT":
    for cell in ("single12k_cold", "single12k_warm", "x4_cold", "x4_warm", "interference_2x40k_cold"):
        ref = REF / ("interference_2x40k" if cell.startswith("interference") else cell) / "bench.jsonl"
        a = {(r["seed"], r["stream"]): r.get("prompt_sha256") for r in rows(SP / ("arm-%s/std/%s/bench.jsonl" % (arm, cell)))}
        b = {(r["seed"], r["stream"]): r.get("prompt_sha256") for r in rows(ref)}
        c = [k for k in a if k in b and a[k] and b[k]]
        print("  %s %-24s %d of %d" % (arm, cell, sum(a[k] == b[k] for k in c), len(c)))

print("Part 2: long run")
for arm in "LVKX":
    d = LG / ("arm-%s" % arm)
    res = json.load(open(d / "resources.json"))
    line = "  arm %s: KFD evicted_ms max %s" % (arm, res.get("kfd_evicted_ms_max"))
    if (d / "server_info.out").exists():
        si = json.load(open(d / "server_info.out"))
        line += "; banner chunk %s; gtt_check %s" % (si.get("chunk"), si.get("gtt_check", "none printed"))
    print(line)
    if arm == "L":
        bf = json.load(open(d / "buffers.json"))
        print("  arm L: KV buffers MiB per card %s; n_ctx %s; kv_unified %s; slots %s" % (bf["kv_total_mib_per_card"], bf["n_ctx"], bf["kv_unified"], bf["n_slots"]))
    for cd in sorted((d / "cells").iterdir()):
        b = json.load(open(cd / "snap_before.json"))["proc"]; a = json.load(open(cd / "snap_after.json"))["proc"]
        gib = (a["read_bytes"] - b["read_bytes"]) / 2**30 if "read_bytes" in a and "read_bytes" in b else None
        kf = a["kfd_evicted_ms"] - b["kfd_evicted_ms"] if a.get("kfd_evicted_ms") is not None and b.get("kfd_evicted_ms") is not None else None
        print("    %-30s rss after %s MiB; disk read %s GiB; KFD evicted ms change %s" % (cd.name, a.get("rss_mib"), "%.2f" % gib if gib is not None else "n/a", kf))
