# Run B1: UD-IQ2_XS S launch (-c 229376 unified, service flags) with -b 2048 -ub 512, localhost:8401 -- AFTER A GPU HANG ON THIS BOOT (AFTER_GPU_HANG_FLAG.txt copied from run 2)
Invariants: kernel 6.8.0-151, lockup_timeout 2000,10000,2000,2000 (compute 10 s), ECC ON (GECC enabled, 30,704 MiB per card), batch flags -b 2048 -ub 512 (launcher env BATCH/UBATCH, documented in start_fn_vulkan.sh header; no script edited), after-hang flag set (boot <boot-id>, three earlier hangs).
Launch 07:33:05Z pid 488592, healthy after 62.8 s (wait_fn rc 0). Stopped 07:48Z by SIGTERM own pid; 8401 closed, VRAM 17.2 MB baseline.
Post-load fit_verdict: fits (rc 0) | B={0: 26891.76, 1: 25299.83} G={0: 1329.1, 1: 0.1} H=1329.95 failed_to_fit_warning=False (fit_verdict_postload.out).
190k probe: PASS. 188,881 tokens, 3/3 needles, TTFT 346.4 s, prefill 545.8 t/s, decode 23.3 t/s, wall 348.7 s.
Shape: PASS, first turns 4/4 (12/12 needles), C1-C5 all PASS (C1 last send 365.1 s before earliest end; C2 89 polls; C3 224,255 tokens; C4 cache_n 88993/89102/22820/23340, prompt_n 22 each; C5 0 purge lines). Walls s1 395.1 / s2 440.9 / s3 411.4 / s4 411.5 s; TTFT 138.0 / 338.1 / 360.4 / 408.1 s; max chunk gap 5.4 s.
End checks: guard --since launch rc 0, kernel_events.txt empty, 0 DeviceLost, count_requests 12/12, --sum-sent 12, peers 30/30 OK, min MemAvailable 33.1 GiB. fit at end: fits (G={0: 1349.1, 1: 5.1}).
Memory peaks (sampler.log): VRAM 27,432 / 26,695 MiB, GTT 1,362 / 18 MiB. amd-smi (5 s): max hotspot 77/76 C, mem temp 64/62 C, power 252/252 W, gfx 99%.

## Comparison with run 2 (same quant, ctx, flags except -b 4096 -ub 1024) (run 2 ran under the default 2 s compute timeout; B1 under 10 s).
| metric | run 2 (4096/1024) | B1 (2048/512) |
|---|---|---|
| per-card buffers (B) MiB | 28,746 / 27,265 | 26,892 / 25,300 (-1,854 / -1,965) |
| compute buffer MiB (server.log) | 3,654.3 / 3,816.2 + host 1,955.6 | 1,799.9 / 1,850.9 + host 1,004.1 |
| GTT peak MiB (sampler) | 2,334 / 19 | 1,362 / 18 |
| VRAM peak MiB (sampler) | 29,302 / 28,326 | 27,432 / 26,695 |
| 190k TTFT s | 270.0 | 346.4 (+28%) |
| 190k prefill t/s | 700.5 | 545.8 (-22%) |
| 190k decode t/s | 25.0 | 23.3 (-7%) |
| per-4096 batch time, median over 0-200k | 5.97 s (max 8.06) | 7.83 s (max 8.98) |
| shape walls s1..s4 | 355.7/357.7/327.8/327.6 | 395.1/440.9/411.4/411.5 (+11% .. +26%) |
| shape TTFT s1..s4 | 121.0/284.9/292.8/324.1 | 138.0/338.1/360.4/408.1 |
| max chunk gap during other prefill | 8.7 s | 5.4 s |
Batch curve: batch_analysis.txt (B1) vs run2_batch_analysis_derived.txt (run 2, derived by me from run 2's server.log print_timing lines with the same method; run 2 never had a batch_analysis file). Smaller micro-batch: per-4096 time rises about 1.3x at every position but stays flat with position (6.2 -> 8.9 s; no jump). Run 2 also had no slowdown cliff (4.9 -> 6.9 s).
Reading (not a proven cause): -ub 512 frees about 1.9-2.0 GiB per card and cuts GTT peak by about 1 GiB on card0, at the cost of about 22% prefill speed, and about 11-26% longer shape walls. Max chunk gap (stall between streamed chunks while another slot prefills) fell from 8.7 to 5.4 s. Confounder: run 2 ran under the default 2 s timeout, B1 under 10 s; neither hung or slowed abnormally. Single run each, no repeat.
