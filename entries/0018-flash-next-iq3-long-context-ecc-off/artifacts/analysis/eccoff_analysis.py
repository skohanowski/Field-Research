#!/usr/bin/env python3
"""Re-derive the prompt-processing step times, sampler peaks and kernel-log counts of entry 0018 from its
published copies. Python 3 standard library only; reads files, writes nothing.

    python3 -I -B eccoff_analysis.py <entry dir>

Step times use the same method as each run's batch_analysis.py (time at every multiple of 4096 prompt tokens,
linearly interpolated between the server's `prompt processing` progress lines of one task), with the 25k bins
extended past 200k, plus the raw per-progress-line steps (2048 tokens each at -b 2048) from 200k on.
"""
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
E1 = ROOT / "runs/2026-11-30-runE1-iq3-c229k-ub512-eccoff/artifacts"
E2 = ROOT / "runs/2026-11-30-runE2-iq3-c262k-ub512-eccoff/artifacts"
PP = re.compile(r"task (\d+) \| prompt processing, n_tokens =\s*(\d+), progress = [\d.]+, t =\s*([\d.]+) s")


def points(log, task):
    pts = set()
    for line in open(log, encoding="utf-8", errors="replace"):
        m = PP.search(line)
        if m and m.group(1) == task:
            pts.add((int(m.group(2)), float(m.group(3))))
    return sorted(pts)


def per4096(pts):
    def t_at(n):
        for (n0, t0), (n1, t1) in zip(pts, pts[1:]):
            if n0 <= n <= n1:
                return t0 + (t1 - t0) * (n - n0) / (n1 - n0)
        return None
    rows, n = [], 4096
    while n <= pts[-1][0]:  # as batch_analysis.py
        a, b = t_at(n - 4096), t_at(n)
        if a is None and n - 4096 < pts[0][0]:
            a = 0.0 if pts[0][0] <= 4096 else None
        if a is not None and b is not None:
            rows.append((n, b - a))
        n += 4096
    return rows


def report_task(name, log, task, steps_from=None):
    pts = points(log, task)
    rows = per4096(pts)
    print("== %s (task %s): %d progress lines, last at %d tokens, t = %.2f s" % (name, task, len(pts), *pts[-1]))
    print("per 4096 tokens: median %.2f s, max %.2f s at %d, n %d" % (
        st.median(r[1] for r in rows), max(r[1] for r in rows), max(rows, key=lambda r: r[1])[0], len(rows)))
    for lo in range(0, 275000, 25000):
        r = [x[1] for x in rows if lo < x[0] <= lo + 25000]
        if r:
            print("  %d-%dk n=%d median %.2f s max %.2f s" % (lo // 1000, (lo + 25000) // 1000, len(r), st.median(r), max(r)))
    if steps_from is not None:
        print("  raw steps between progress lines from %d tokens (tokens, t s, step s):" % steps_from)
        for (n0, t0), (n1, t1) in zip(pts, pts[1:]):
            if n1 > steps_from:
                print("    %d -> %d  t=%.2f  step %.2f s for %d tokens" % (n0, n1, t1, t1 - t0, n1 - n0))


def sampler(name, log, window=None):
    rx = re.compile(r't=(\S+) el_s=(\d+) .*memavail_kb=(\d+) vram_mb_sysfs="(\d+) (\d+)" gtt_mb_sysfs="(\d+) (\d+)"')
    rows = [rx.search(l) for l in open(log, encoding="utf-8")]
    rows = [m.groups() for m in rows if m]
    v0 = max(int(r[3]) for r in rows); v1 = max(int(r[4]) for r in rows)
    g0 = max(int(r[5]) for r in rows); g1 = max(int(r[6]) for r in rows)
    mn = min(int(r[2]) for r in rows)
    print("== sampler %s: %d samples; peak VRAM card0/card1 %d / %d MiB; peak GTT %d / %d MiB; min MemAvailable %.1f GiB"
          % (name, len(rows), v0, v1, g0, g1, mn / 1048576))
    if window:
        print("  samples %s to %s (time, VRAM card0 card1 MiB, GTT card0 card1 MiB):" % window)
        for r in rows:
            if window[0] <= r[0] <= window[1]:
                print("    %s  %s %s  %s %s" % (r[0], r[3], r[4], r[5], r[6]))


def kernel_counts(name, log):
    pats = ["GECC is enabled", "GECC is disabled", "GECC will be disabled in next boot cycle", "MEM ECC is active",
            "PSP set boot config failed", "VRAM: 30704M", "VRAM: 32752M", "ring .* timeout", "\\*ERROR\\*",
            "amdgpu .*(fail|error)", "DeviceLost|device lost", "Hypervisor detected: KVM"]
    text = open(log, encoding="utf-8").read().splitlines()
    print("== kernel log %s: %d lines" % (name, len(text)))
    for p in pats:
        print("  %-45s %d" % (p, sum(1 for l in text if re.search(p, l, re.I))))


report_task("E1 190k probe (-c 229376)", E1 / "server.log", "0")
report_task("E2 255k probe (-c 262144)", E2 / "server.log", "0", steps_from=200000)
report_task("E2 190k probe (-c 262144, second request of the launch)", E2 / "server.log", "201")
sampler("E1", E1 / "sampler.log")
sampler("E2", E2 / "sampler.log", window=("19:31:00", "19:44:00"))
kernel_counts("boot 1", ROOT / "artifacts/ecc-change/boot1/journal_k_boot.txt")
kernel_counts("boot 2", ROOT / "artifacts/ecc-change/boot2/journal_k_boot.txt")
