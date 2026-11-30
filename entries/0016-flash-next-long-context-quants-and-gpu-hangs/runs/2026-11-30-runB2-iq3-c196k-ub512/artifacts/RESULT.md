# Run B2: UD-IQ3_XXS -c 196608 (service flags, production context) with -b 2048 -ub 512, localhost:8401 -- AFTER A GPU HANG ON THIS BOOT
Invariants: kernel 6.8.0-151, lockup_timeout 2000,10000,2000,2000 (compute 10 s), ECC ON (GECC enabled, 30,704 MiB per card), batch flags -b 2048 -ub 512 (launcher env BATCH/UBATCH, no script edited), after-hang flag set (AFTER_GPU_HANG_FLAG.txt).
INSTRUCTION_NOTE.txt: probe to be sent even if fit says OVER (as in I3). It was not needed: the fit verdict is now "fits".
Launch 07:48:49Z pid 493727, healthy after 70.1 s. Stopped 08:46Z (SIGTERM own pid); 8401 closed, VRAM 17.2 MB baseline.
Post-load fit_verdict: fits (rc 0) | B={0: 29005.31, 1: 29674.36} G={0: 501.1, 1: 0.1} H=1369.70 failed_to_fit_warning=True (the warning is "n_gpu_layers already set by user to 99, abort" from common_fit_params, benign, present in every launch). I3 was OVER with B={0: 30336.54, 1: 31146.3}. Compute buffers now 1,502.4 / 1,888.4 MiB + host 868.6 (I3: see its server.log).
190k probe: PASS. 188,881 tokens, 3/3 needles, TTFT 803.0 s, prefill 235.3 t/s, decode 23.9 t/s, wall 805.2 s. Post-checks PASS.
Shape (sent because the probe passed and the clock allowed; NOT expected to pass: the shape holds 224,255 tokens, the pool is 196,608): FAIL. s1_big FAIL (stream ended without finish_reason, answer cut at 1317.8 s), s2_big FAIL (same), s3_small UNVERIFIED (no finish_reason), s4_small FAIL (HTTP 500 "Context size has been exceeded."). C1 PASS, C2 PASS, C3 UNVERIFIED (no usage), C4 UNVERIFIED (no usage), C5 FAIL (11 "failed to find free space in the KV cache" lines). Cause: context pool smaller than the shape needs, not a hang. No GPU or kernel event.
End checks: guard --since launch rc 0, kernel_events.txt empty, 0 DeviceLost, no devcoredump, peers 115/115 OK, min MemAvailable 33.5 GiB. Request count: 'new prompt,' 9 vs sent log 10 (the s4 request was rejected with HTTP 500 and has no log line; count_requests not run with an exact expectation).
Memory: VRAM peak card0 29,484, card1 30,622 MiB (card1 near full but B fits); GTT peak 1,402 / 404 MiB (I3: 2,616 / 1,413). fit at end: fits (G={0: 1389.1, 1: 391.1}). amd-smi: max hotspot 72/72 C, mem 60/60 C, power 253/252 W.

## Comparison with I3 (same quant and ctx, -b 4096 -ub 1024, 10 s timeout, same boot condition)
| metric | I3 (4096/1024) | B2 (2048/512) |
|---|---|---|
| fit verdict | OVER (card1 31,146 MiB > 30,704) | fits (29,005 / 29,674 MiB) |
| 190k TTFT | 1,596.8 s | 803.0 s (-50%) |
| prefill t/s (average) | 118.3 | 235.3 (x2.0) |
| decode t/s | 24.7 | 23.9 |
| GTT peak MiB | 2,616 / 1,413 | 1,402 / 404 |
| per-4096 batch time median / max | 37.3 s / 56.8 s | 8.0 s / 51.2 s |
Batch curve B2 (batch_analysis.txt, s per 4096 median/max): 0-25k 6.2/6.7; 25-50k 6.2/6.4; 50-75k 6.9/7.3; 75-100k 7.8/8.0; 100-125k 8.3/25.8; 125-150k 22.0/24.2; 150-175k 38.7/50.1; 175-200k 47.4/51.2. I3: 11.3, 23.8, 28.7, 43.3, 51.8, 37.3, 41.3, 49.5 (medians per 25k).
Reading: the slowdown is NOT removed. Up to ~110k tokens -ub 512 is about 2-6x faster per batch than I3 (8 s vs 43-52 s at 75-125k), but from ~110k the batch time climbs again to 47-51 s, the same plateau as I3, so the tail of the 190k prompt is as slow as before. Card1 VRAM is at 30.6 GiB (near full; I3: 30.7 GiB) during the run even though the buffers now fit; whether the climb is a memory-pressure effect or something that depends on position is not shown by this single run. Run 1/I3 hung at ~102k under the 2 s timeout; B2 passed the 190k under 10 s with no kernel event.
