# Verification (second-agent recomputation)

A second agent recomputed this run's table figures from the raw rows (`cells/bench_cold.jsonl`, `cells/bench_warm.jsonl`) and `aider/stats.txt`, with a script that was kept in a scratch directory and removed afterwards, so it is not published. The script first reproduced the published 0016 M2 row from both the repository copy of 0016's artifacts and the raw run (32.03 t/s, 14.85 s, 2.20 s, 52.2 t/s, 7.76 s, 46 of 60). Definitions used: cold decode and first token are medians over the 3 conc-1 cold rows (seeds 0 to 2); warm single-stream first token is the median over the conc-1 warm rows with seed 1 to 3 (the `primer` flag is true on every single-stream warm row and cannot be used to select); warm four-stream aggregate is, per measured call (seeds 1 to 3), total completion tokens divided by (latest end minus earliest start over the 4 streams), then the median over calls; mean warm multi-stream first token is the per-call mean over 4 streams, then the median over the 3 calls; rounding half up. Aider figures are read from `aider/stats.txt`.

| item | recomputed |
|---|---|
| cold single-stream decode (median of 3) | 21.32 t/s |
| first token, cold single (median of 3) | 8.98 s |
| warm single-stream first token | 1.49 s |
| four warm streams, aggregate | 49.9 t/s (per call 49.92 / 50.30 / 49.66) |
| mean warm multi-stream first token | 4.72 s (per call 4.718 / 4.693 / 5.193) |
| aider subset 60 | 42 of 60 within 2 tries; 60 finished; 23 first try; 0 malformed; 0 error outputs; 0 exhausted context |

Match with the operator's RESULT.md: yes, all six figures match RESULT.md (21.3, 8.98, 1.49, 49.9, 4.72, 42 of 60).

Other checks by the second agent: 36 requests in window. All 35 rows ok; stop 8 / length 27. Warm cache_n 11040 on the one-stream rows and 11040 to 11046 on the four-stream rows. ROCm0/ROCm1 devices; 'thinking = 0'; 0 reasoning chunks; warm-up starts with '<think>' newline newline '</think>'. kernel_events empty; guard_end rc 0; fit_verdict UNVERIFIED rc 3. No '<think' in aider files. Peer check 162 of 162 ok. aider.rc file is absent (RESULT.md says exit code unknown); stats.txt reports all 60 test cases. Same-night control for the HIP arms.
