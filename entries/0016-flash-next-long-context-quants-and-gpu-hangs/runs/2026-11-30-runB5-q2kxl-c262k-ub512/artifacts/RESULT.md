# Run B5: UD-Q2_K_XL -c 262144 (service flags) with -b 2048 -ub 512, localhost:8401 -- AFTER A GPU HANG ON THIS BOOT
Invariants: kernel 6.8.0-151, lockup_timeout 2000,10000,2000,2000 (read before launch), ECC ON (30,704 MiB per card), batch flags -b 2048 -ub 512 (launcher env BATCH/UBATCH, no script edited), after-hang flag set, build llama.cpp 6ef57cca0.
Clock: launch 10:07:33Z (window ends 13:30Z), healthy after 65.6 s. Probe start 10:09:30Z, shape start 10:19:09Z, last activity 10:43:25Z (server SIGTERM by own pid). 8401 closed, VRAM 17.2 MB baseline both cards, no llama-server, probe or amd-smi process left.
Post-load fit_verdict: fits (rc 0) | B={0: 28551.65, 1: 28513.3} G={0: 1465.1, 1: 0.1} H=1465.45 failed_to_fit_warning=False. Compute buffers 1,954.8 / 2,484.3 MiB + host 1,139.6. fit at end: fits (G={0: 1485.1, 1: 504.1}). INSTRUCTION_NOTE not needed (verdict not OVER).
255k probe (same parameters as I1b): PASS. prompt_tokens 254,894, 3/3 needles, finish stop, TTFT 565.7 s, prefill 451.0 t/s average, decode 22.0 t/s, wall 568.2 s, max chunk gap 0.06 s. Post-checks all PASS (pid alive, /health 200, 16-token follow-up, guard clean, server.log clean).
Shape (2x89k + 2x23k): verdict PASS, 4/4 first turns, C1-C5 all PASS (C1 last send 1314 s before earliest end; C2 285 polls with four busy slots; C3 224,237 tokens in slots; C4 cache_n 88993/89093/22811/23340, prompt_n 22 each; C5 0 purge lines, 8 id selections each id twice).
Shape walls s1 1344.1 / s2 1422.8 / s3 1393.3 / s4 1393.8 s; TTFT 571.5 / 1259.5 / 1309.3 / 1390.4 s; decode t/s 0.07 / 0.34 / 0.63 / 15.6; max chunk gap 29.0 / 12.1 / 12.1 / 0.09 s.
End checks: guard --since launch rc 0, kernel_events.txt empty, journal grep timeout/ring/lost/wedged/fault 0 lines, 0 DeviceLost/terminate, no devcoredump, count_requests 11/11, --sum-sent 11, peers 68/68 OK, min MemAvailable 33.2 GiB.
Peaks (sysfs sampler): VRAM 29,201 / 30,196 MiB, GTT 1,498 / 517 MiB. amd-smi: max hotspot 74/73 C, mem temp 64/62 C, power 252/253 W, gfx util 99%.
Slowdown: YES. Single probe per-4096 (batch_analysis.txt): median 7.69 s, flat 6.1 s (0-50k) to 9.1 s (225-250k), then from the 2048-step ending at 239,616 (after 237,568 tokens, t=437 s) the rate falls from ~450 to 120-180 t/s (about 25-33 s per 4096, 3-4x), to the end at 254,890. Shape: all four streams crawled (aggregate prefill 49-70 t/s during the 89k prefills; decode 0.07-0.63 t/s for three streams while another prefilled).

## Comparison
| metric | B4 Q2_K_XL c229376 2048/512 | B5 Q2_K_XL c262144 2048/512 | I1b IQ2_XS c262144 4096/1024 |
|---|---|---|---|
| per-card buffers MiB | 28,142 / 27,625 | 28,552 / 28,513 | 29,539 / 27,948 |
| VRAM peak MiB (sysfs) | 28,682 / 29,012 | 29,201 / 30,196 | card0 29,934 (card1 28.7-29.2k) |
| GTT peak MiB | 1,362 / 18 | 1,498 / 517 | 3,093 / 16 |
| probe | 190k: 188,881 tok | 255k: 254,894 tok | 255k: 254,894 tok |
| TTFT s | 337.7 | 565.7 | 922.0 |
| prefill t/s | 559.9 | 451.0 | 276.6 |
| decode t/s | 23.7 | 22.0 | 22.7 |
| per-4096 median s | 7.61 | 7.69 | ~5-6.6 to 152k, then 21-32 |
| slowdown onset | none | ~237k tokens (to ~27-33 s per 4096) | ~152-155k (to 21-32 s per 4096) |
| shape walls s | 393/437/408/408 | 1344/1423/1393/1394 | not run |
| shape TTFT s | 137.5/336.3/357.9/405.2 | 571.5/1259.5/1309.3/1390.4 | not run |
| shape max chunk gap s | 5.4 | 29.0 | n/a |
Reading (not a proven cause): at c262144 card1 compute buffer grew to 2,484 MiB (B4 1,851) and card1 VRAM peaked at 30,196 of 30,704 MiB with GTT 517 MiB appearing on card1; the slowdown onset and the much slower shape coincide with that. Single run each.
