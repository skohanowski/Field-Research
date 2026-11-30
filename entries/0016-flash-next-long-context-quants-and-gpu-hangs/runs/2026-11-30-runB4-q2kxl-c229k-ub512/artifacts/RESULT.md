# Run B4: UD-Q2_K_XL -c 229376 (service flags) with -b 2048 -ub 512, localhost:8401 -- AFTER A GPU HANG ON THIS BOOT
Invariants: kernel 6.8.0-151, lockup_timeout 2000,10000,2000,2000 (compute 10 s; read before launch), ECC ON (30,704 MiB per card), batch flags -b 2048 -ub 512 (launcher env BATCH/UBATCH, no script edited), after-hang flag set, build llama.cpp 6ef57cca0.
Clock: launch 09:50:47Z (window ends 13:30Z), healthy after 65.8 s. Stopped 10:06Z by SIGTERM own pid; 8401 closed, VRAM 17.2 MB baseline, no llama-server, sampler or probe process left.
Post-load fit_verdict: fits (rc 0) | B={0: 28141.76, 1: 27624.83} G={0: 1329.1, 1: 0.1} H=1329.95 failed_to_fit_warning=False. Compute buffers 1,799.9 / 1,850.9 MiB + host 1,004.1. fit at end: fits (G={0: 1349.1, 1: 5.1}).
190k probe: PASS. 188,881 tokens, 3/3 needles, TTFT 337.7 s, prefill 559.9 t/s, decode 23.7 t/s, wall 339.9 s. Post-checks PASS.
Shape: PASS, first turns 4/4, C1-C5 all PASS (C1 last send 362.6 s before earliest end; C2 88 polls; C3 224,237 tokens; C4 cache_n 88993/89093/22811/23340, prompt_n 22; C5 0 purge lines). Walls s1 392.6 / s2 437.4 / s3 407.8 / s4 408.4 s; TTFT 137.5 / 336.3 / 357.9 / 405.2 s; max chunk gap 5.4 s.
End checks: guard --since launch rc 0, kernel_events.txt empty, 0 DeviceLost, no devcoredump, count_requests 11/11, --sum-sent 11, peers OK, min MemAvailable 32.9 GiB.
Memory peaks: VRAM 28,682 / 29,012 MiB, GTT 1,362 / 18 MiB. amd-smi: max hotspot 75/77 C, mem temp 64/62 C, power 252/253 W.
Slowdown: none. Per-4096 time (batch_analysis.txt): median 7.61 s, max 8.73 s; flat with position 6.1 s (0-50k) to 8.6 s (175-200k), no jump.

## Comparison
| metric | I2 Q2_K_XL 4096/1024 (10 s timeout) | B4 Q2_K_XL 2048/512 | B1 IQ2_XS 2048/512 |
|---|---|---|---|
| per-card buffers MiB | 29,996 / 29,590 | 28,142 / 27,625 | 26,892 / 25,300 |
| 190k TTFT s | 980.4 | 337.7 (-66%) | 346.4 |
| prefill t/s | 192.7 | 559.9 (x2.9) | 545.8 |
| decode t/s | 24.4 | 23.7 | 23.3 |
| per-4096 median / max s | 21.6-37 s at 75-200k (max 50.3) | 7.61 / 8.73 | 7.83 / 8.98 |
| GTT peak MiB | 2,704 (card0) | 1,362 / 18 | 1,362 / 18 |
| shape | not compared (see I2 RESULT.md) | PASS, walls 393/437/408/408 s | PASS, walls 395/441/411/412 s |
Reading (not a proven cause): at -ub 512 Q2_K_XL behaves like IQ2_XS (B1) on every number; the I2 slowdown (4.8 s at 0-25k, 16-50 s from 25k on, with GTT up to 2.7 GiB) is absent. Single run each.
