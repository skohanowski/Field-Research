# Verification (second-agent recomputation)

A second agent recomputed this run's table figures from the raw rows (`cells/bench_cold.jsonl`, `cells/bench_warm.jsonl`) and `aider/stats.txt`, with a script that was kept in a scratch directory and removed afterwards, so it is not published. The script first reproduced the published 0016 M2 row from both the repository copy of 0016's artifacts and the raw run (32.03 t/s, 14.85 s, 2.20 s, 52.2 t/s, 7.76 s, 46 of 60). Definitions used: cold decode and first token are medians over the 3 conc-1 cold rows (seeds 0 to 2); warm single-stream first token is the median over the conc-1 warm rows with seed 1 to 3 (the `primer` flag is true on every single-stream warm row and cannot be used to select); warm four-stream aggregate is, per measured call (seeds 1 to 3), total completion tokens divided by (latest end minus earliest start over the 4 streams), then the median over calls; mean warm multi-stream first token is the per-call mean over 4 streams, then the median over the 3 calls; rounding half up. Aider figures are read from `aider/stats.txt`.

| item | recomputed |
|---|---|
| cold single-stream decode (median of 3) | 50.43 t/s |
| first token, cold single (median of 3) | 6.01 s |
| warm single-stream first token | 0.90 s |
| four warm streams, aggregate | 88.1 t/s (per call 87.64 / 88.12 / 89.09) |
| mean warm multi-stream first token | 3.20 s (per call 3.490 / 3.200 / 2.774) |
| aider subset 60 | 25 of 60 within 2 tries; 60 finished; 8 first try; 2 malformed responses (1 exercise); 3 error outputs; 0 exhausted context |

Match with the operator's RESULT.md: yes, all six figures match RESULT.md (50.4, 6.01, 0.90, 88.1, 3.20, 25 of 60).

Other checks by the second agent: 36 requests in window. All 35 rows ok; stop 11 / length 24. Warm cache_n 11051 on the one-stream rows and 11051 to 11057 on the four-stream rows. Vulkan devices; 'thinking = 0'; 0 reasoning chunks; warm-up starts with '<think></think>'. kernel_events empty; guard_end rc 0; fit 'fits'. No '<think' in aider files. Peer check 83 of 83 ok. aider rc 0. The 3 error outputs exceed the operator plan's limit of 1, so RESULT.md marks the aider figure UNVERIFIED by the plan rule; the caveat should carry into the table. cells.rc file absent (cells_chain.txt shows rc 0 for each step; bench_rc.txt shows 14 rc=0).
