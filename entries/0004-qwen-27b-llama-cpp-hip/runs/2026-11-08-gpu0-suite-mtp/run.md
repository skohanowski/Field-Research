---
status: unverified
---

# Five-cell suite with three slots on the first card (GPU0)

Run status is `unverified`: five cells were measured on one server instance and none was checked independently.

## Purpose

The configuration with three slots on the card at bus address 0000:01:00.0 (the other card than runs 1 and 2): one cold 12k stream (S1), three cold 12k streams (S2), three warm 12k streams (S3), a 40k overlap pair (S4) and two cold 12k streams (S5), with `-b 4096 -ub 1024`, three drafts, 196608 tokens of shared context.

## Differences from procedure

- **Local cells.** `x3_cold`, `x3_warm`, `x2_cold` and `interference_2x40k_cold` are not cells of the method, which defines four-stream cells. `single12k_cold` is run with a 400-token limit instead of 600.
- **Output limit.** Most rows end at the 400-token limit (20 of 24 rows, including the S3 primer row), so decode rates cover 400 tokens.
- **Suite order.** S1 ran first on a cold card, so its three rows run at rising temperature (decode 35.95, 31.58, 28.58 t/s, prefill 426.8, 373.7, 330.2 t/s).
- **Flags changed from runs 1 and 2:** `-np 3`, `-cram 8192`, `--ctx-checkpoints 4`, no `--slot-prompt-similarity`, explicit `--presence-penalty 0.0 --frequency-penalty 0.0`, port 11435 (`procedure.md`).
- **Not run:** nothing within the suite was skipped. The method's other cells (`single12k_warm`, `x4_cold`, `x4_warm`, the aider subset) were not part of this suite.
- **Thermal sampling.** `artifacts/B/thermal.log` holds four snapshots, all taken with the card idle (after load, twice; at the end of the suite; after the server was stopped). The sampler of the first card's temperatures during the cells is `artifacts/B/gpu0temps_S*.log` (one line every 5 s, three unlabelled columns; the second is taken to be junction temperature). The amd-smi throttle state under load was not sampled.
- The suite ran under a wrapper that waited for a thermal margin of at least 15 C and ran the thermal guard before each cell, and ran a soak watchdog during each cell. The wrapper, the client and the prompt corpus are not in the folder. The launcher `artifacts/launch.sh` is a parameterised copy; the recorded command line is `artifacts/B/cmdline.txt`.
- The source suite directory also holds a first suite (`A`) with speculation off and `-c 294912`, which is the plain-decode suite published as [`../2026-11-08-gpu0-suite-plain/`](../2026-11-08-gpu0-suite-plain/run.md); it is not part of this run's folder.

## Outcome

No cell failed and no watchdog tripped (`artifacts/B/suite.log`, final line `ALLDONE`). Every figure is `unverified`; each was recomputed from the saved client rows by the author of the folder (`artifacts/derive_stats.py`).

- **S1, `single12k_cold` (3 rows):** decode median 31.58 t/s (28.58 to 35.95), prefill 373.7 t/s (330.2 to 426.8), first token 32.33 s (28.31 to 36.59), acceptance median 0.584 (`results.jsonl:1`).
- **S2, `x3_cold` (2 runs, 6 rows):** decode 11.93 t/s per stream (5.93 to 18.41), aggregate 9.80 t/s (runs 9.79 and 9.82), first token 88.70 s median (52.22 to 100.44), wall 122.6 and 122.2 s (`results.jsonl:2`).
- **S3, `x3_warm` (runs 1 and 2, 6 rows):** decode 18.39 t/s per stream (16.31 to 20.95), aggregate 35.25 t/s (runs 34.21 and 36.30), first token 10.54 s (10.17 to 10.56), 11040 to 11045 prompt tokens reused of about 12066 on every row, wall 35.1 and 33.1 s (`results.jsonl:3`). The cold primer run took 121.1 s with an aggregate of 9.50 t/s (`artifacts/B/suite.log`).
- **S4, `interference_2x40k_cold` (1 pair):** stream 1 decodes 2.85 t/s over its life and 0.24 t/s inside the 165.7 s window in which stream 2 prefills (coverage 1.0); stream 2 decodes 14.38 t/s after its first token at 165.72 s; wall 332.7 s (`results.jsonl:4`).
- **S5, `x2_cold` (2 runs, 4 rows):** decode 13.52 t/s per stream (9.59 to 17.13), aggregate 8.05 t/s (runs 7.92 and 8.18), first token 67.57 s (`results.jsonl:5`).
- **Draft acceptance:** 6142 accepted of 10595 drafted over all 24 rows (0.580); per-cell values in `artifacts/B/analysis.txt`.
- **Launch invariants:** 15 of 15 pass (`artifacts/B/invariants.txt`): pinned binary, clean tree, one ROCm device, `n_slots = 3` with `n_ctx_slot = 196608` and `kv_unified`, GPU memory 27297 MB on the selected card and 16 MB on the other, corpus checksum matches, publisher ok.
- **Temperatures:** the first card's sampler reads at most 59 (first column), 77 (second) and 70 (third column) degrees C over the five cells (`artifacts/B/gpu0temps_S*.log`). Guard margins printed 50.0 C at launch and 52.0 C after the suite (`artifacts/final_guard.txt`); the cool-down wait printed 56.0, 34.0, 34.0, 34.0 and 30.0 C before S1 to S5 (`artifacts/B/suite.log`).
- **Kernel log:** not saved. The original report states 3243 earlier `SVM mapping failed` lines and two workqueue notices at server start of the first suite, and no amdgpu error, reset or ring failure (`artifacts/source-report-excerpts.txt`, `REPORT.md:63-65`).

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 02:56:02 | Previous server start (suite A, not copied) | `artifacts/source-report-excerpts.txt` (`REPORT.md:70`) |
| 03:14:11 | Suite B server launched (18 min 09 s later); healthy 03:14:18 | `artifacts/B/times.txt` |
| 03:15:00 | Suite start | `artifacts/B/times.txt` |
| 03:15:01 | S1 first request | `results.jsonl:1` (run id) |
| 03:17:16 | S2 starts | `results.jsonl:2`, `artifacts/B/suite.log` |
| 03:21:21 | S3 starts (primer run 0 at 03:21:22; measured runs from 03:23:22) | `artifacts/B/suite.log`, `results.jsonl:3` |
| 03:24:31 | S4 starts | `results.jsonl:4` |
| 03:30:04 | S5 starts | `results.jsonl:5` |
| 03:33:30 | Suite end; server gone 03:33:32 | `artifacts/B/times.txt` |

## Sources

All files are in this run folder. Figures: `results.jsonl`; `artifacts/B/` (`S1` to `S5` client rows, `analysis.txt`, `suite.log`, `cmdline.txt`, `cmd_template.txt`, `template_src_line5.txt`, `template_src.sha256`, `invariants.txt`, `server.log`, `thermal.log`, `gpu0temps_S*.log`, `server_env.txt`, `vram_after_load.txt`, `guard_*.txt`, `times.txt`, `corpus_sha.txt`); `artifacts/summarize_jsonl_ALL.txt` (the source summary of the client rows, without column headers; its S3 line pools the cold primer run, 17.47 t/s median per stream, against 18.39 t/s for the measured runs only); `artifacts/final_guard.txt`; `artifacts/build-and-model.txt`; `artifacts/source-report-excerpts.txt`. `artifacts/launch.sh` and `artifacts/derive_stats.py` are tools written for this folder. In the copied `server.log` files the leading elapsed-time stamp `m.ss.mmm.uuu` is written `m:ss.mmm.uuu` so that it is not read as an address; nothing else in the logs was changed except paths.
