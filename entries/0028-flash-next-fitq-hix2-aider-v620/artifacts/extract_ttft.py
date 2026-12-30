#!/usr/bin/env python3
"""Make ttft-per-request.tsv from a hix2 server log (the full log of the second window is not published).

Usage: python3 -I extract_ttft.py <server.log> <out.tsv>
Takes every "[hix2-serve] req=N ... ttft=..ms total=..ms dec=..tok/s" line with N above 3 (requests 1 to 3 are the
harness's own calibration and first-answer requests).
"""
import re, sys
rx = re.compile(r"^\[hix2-serve\] req=(\d+) (\S+) prompt=(\d+) gen=(\d+) finish=(\S+) ttft=([\d.]+)ms total=([\d.]+)ms dec=([\d.]+)tok/s")
with open(sys.argv[2], "w") as out:
    out.write("req\tprompt_tokens\tcompletion_tokens\tfinish\tttft_s\ttotal_s\tdecode_tok_s\n")
    for l in open(sys.argv[1], errors="replace"):
        m = rx.match(l)
        if m and int(m[1]) > 3:
            out.write("%s\t%s\t%s\t%s\t%.3f\t%.3f\t%.1f\n" % (m[1], m[3], m[4], m[5], float(m[6]) / 1000, float(m[7]) / 1000, float(m[8])))
