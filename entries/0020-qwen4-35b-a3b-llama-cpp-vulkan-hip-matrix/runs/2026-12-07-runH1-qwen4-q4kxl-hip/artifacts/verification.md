# Verification (second-agent recomputation)

A second agent recomputed this run's table figures from the raw rows (`cells/bench_cold.jsonl`, `cells/bench_warm.jsonl`) and `aider/stats.txt`, with a script that was kept in a scratch directory and removed afterwards, so it is not published. The script first reproduced the published 0016 M2 row from both the repository copy of 0016's artifacts and the raw run (32.03 t/s, 14.85 s, 2.20 s, 52.2 t/s, 7.76 s, 46 of 60). Definitions used: cold decode and first token are medians over the 3 conc-1 cold rows (seeds 0 to 2); warm single-stream first token is the median over the conc-1 warm rows with seed 1 to 3 (the `primer` flag is true on every single-stream warm row and cannot be used to select); warm four-stream aggregate is, per measured call (seeds 1 to 3), total completion tokens divided by (latest end minus earliest start over the 4 streams), then the median over calls; mean warm multi-stream first token is the per-call mean over 4 streams, then the median over the 3 calls; rounding half up. Aider figures are read from `aider/stats.txt`.

| item | recomputed |
|---|---|
| cold single-stream decode (median of 3) | 24.44 t/s |
| first token, cold single (median of 3) | 4.45 s |
| warm single-stream first token | 0.74 s |
| four warm streams, aggregate | 71.3 t/s (per call 70.54 / 72.23 / 71.29) |
| mean warm multi-stream first token | 2.44 s (per call 2.444 / 2.343 / 2.592) |
| aider subset 60 | 15 of 60 within 2 tries; 60 finished; 8 first try; 2 malformed responses (2 exercises); 2 error outputs; 0 exhausted context |

Match with the operator's RESULT.md: yes, all six figures match RESULT.md (24.4, 4.45, 0.74, 71.3, 2.44, 15 of 60).

Other checks by the second agent: 36 requests in window. All 35 rows ok; stop 10 / length 25. Warm cache_n 11051 on the one-stream rows and 11051 to 11057 on the four-stream rows. server.log devices ROCm0 and ROCm1 (Radeon Pro V620, 32752 MiB each); 'thinking = 0'; 0 reasoning chunks; warm-up starts with '<think></think>'. kernel_events empty; guard_end rc 0. fit_verdict UNVERIFIED rc 3 (Vulkan-only parser), as reported. No '<think' in aider files. Peer check 98 of 98 ok. aider rc 0. 2 error outputs exceed the plan limit of 1, so RESULT.md carries the UNVERIFIED-by-plan-rule caveat on the aider figure.
