# Verification (second-agent recomputation)

A second agent recomputed this run's table figures from the raw rows (`cells/bench_cold.jsonl`, `cells/bench_warm.jsonl`) and `aider/stats.txt`, with a script that was kept in a scratch directory and removed afterwards, so it is not published. The script first reproduced the published 0016 M2 row from both the repository copy of 0016's artifacts and the raw run (32.03 t/s, 14.85 s, 2.20 s, 52.2 t/s, 7.76 s, 46 of 60). Definitions used: cold decode and first token are medians over the 3 conc-1 cold rows (seeds 0 to 2); warm single-stream first token is the median over the conc-1 warm rows with seed 1 to 3 (the `primer` flag is true on every single-stream warm row and cannot be used to select); warm four-stream aggregate is, per measured call (seeds 1 to 3), total completion tokens divided by (latest end minus earliest start over the 4 streams), then the median over calls; mean warm multi-stream first token is the per-call mean over 4 streams, then the median over the 3 calls; rounding half up. Aider figures are read from `aider/stats.txt`.

| item | recomputed |
|---|---|
| cold single-stream decode (median of 3) | 51.64 t/s |
| first token, cold single (median of 3) | 5.89 s |
| warm single-stream first token | 0.92 s |
| four warm streams, aggregate | 90.4 t/s (per call 90.93 / 81.89 / 90.44) |
| mean warm multi-stream first token | 3.36 s (per call 3.362 / 3.287 / 3.873) |
| aider subset 60 | 19 of 60 within 2 tries; 60 finished; 6 first try; 0 malformed; 0 error outputs; 0 exhausted context |

Match with the operator's RESULT.md: yes, all six figures match RESULT.md (RESULT.md rounds decode to 51.6).

Other checks by the second agent: 36 requests in window (count_requests.out). All 35 cell rows status ok, finish_reason stop 9 / length 26. Warm rows cache_n 11051 on all 3 single and 11051 to 11057 on the 12 measured x4 streams. server.log devices Vulkan0 and Vulkan1 (Radeon Pro V620, RADV NAVI21, 32752 MiB each); 'thinking = 0'; 0 reasoning chunks; warm-up reply starts with literal '<think></think>'. kernel_events.txt empty; guard_end rc 0 (margin 54 C); fit_verdict 'fits' (computed against 30,704 MiB). No '<think' in any of the 60 aider chat-history files. Peer check 97 of 97 ok. aider rc 0; 60 per-exercise results.
