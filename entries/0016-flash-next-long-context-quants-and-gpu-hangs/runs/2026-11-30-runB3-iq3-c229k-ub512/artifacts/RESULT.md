# Run B3: UD-IQ3_XXS -c 229376 (service flags) with -b 2048 -ub 512, localhost:8401 -- AFTER A GPU HANG ON THIS BOOT
Invariants: kernel 6.8.0-151, lockup_timeout 2000,10000,2000,2000 (compute 10 s; read before launch), ECC ON (30,704 MiB per card), batch flags -b 2048 -ub 512 (launcher env BATCH/UBATCH, no script edited), after-hang flag set (AFTER_GPU_HANG_FLAG.txt), build llama.cpp 6ef57cca0 (b12191), binary sha256 8f88bf1e...
INSTRUCTION_NOTE.txt: probe to be sent even if fit says OVER; not needed, verdict was "fits".
Clock: launch 09:05:56Z (before-launch check 09:05:52Z; window ends 13:30Z), healthy after 64.0 s. Stopped ~09:50Z by SIGTERM own pid; 8401 closed, VRAM 17.2 MB baseline.
Deviation (operator error, not a server event): the first probe launch at 09:07:16Z had its stdout discarded; I killed it ~2 s after send (server log: cancel task). Evidence in aborted_first_probe_attempt/. The probe was re-sent at 09:07:30Z. Server log therefore shows 12 'new prompt,' lines vs 11 in sent_requests.log (the aborted one is the 12th; count_requests 12/12 with that included).
Post-load fit_verdict: fits (rc 0) | B={0: 29557.81, 1: 29891.80} G={0: 501.1, 1: 0.1} H=1505.20 failed_to_fit_warning=True (benign "n_gpu_layers already set by user"). Compute buffers 1,799.9 / 1,850.9 MiB + host 1,004.1. Card1 margin to 30,704 MiB is 812 MiB. fit at end: fits (G={0: 1963.1, 1: 542.1}).
190k probe: PASS. 188,881 tokens, 3/3 needles, TTFT 1,062.6 s, prefill 177.8 t/s, decode 24.1 t/s, wall 1,064.8 s. Post-checks all PASS.
Shape (2x90k + 2x24k): PASS, first turns 4/4, C1-C5 all PASS (C1 last send 1,326.7 s before earliest end; C2 289 polls all-busy; C3 224,237 tokens; C4 cache_n 88993/89093/22811/23340, prompt_n 22 each; C5 0 purge lines). Walls s1 1,356.7 / s2 1,440.5 / s3 1,410.9 / s4 1,411.5 s; TTFT 577.7 / 1,268.4 / 1,321.5 / 1,408.3 s; max chunk gap 29.0 s (s1 during other prefill).
End checks: guard --since launch rc 0, kernel_events.txt empty, 0 DeviceLost, no devcoredump, peers OK, min MemAvailable 32.6 GiB, count_requests 12/12 (incl. 1 aborted), --sum-sent 11.
Memory peaks (sampler.log): VRAM 30,065 / 30,696 MiB (card1 within 8 MiB of 30,704), GTT 1,976 / 555 MiB. amd-smi (5 s): max hotspot 72/72 C, mem temp 56/56 C, power 252/252 W.

## Where the slowdown starts
batch_analysis.txt (per-4096 time vs position, task 3): 0-75k flat 6.0-6.9 s median (3.4-3.7 s per 2048 step); step time jumps at ~76-78k tokens (3.72 -> 7.51 -> 9.15 -> 11 s per 2048) and keeps rising: 75-100k 25.1, 100-125k 29.7, 125-150k 33.0, 150-175k 39.8, 175-200k 48.4 s median per 4096 (max 51.7). Same plateau as I3/B2, but starting earlier (~77k vs B2 ~110k).

## Comparison (single run each)
| metric | B1 IQ2_XS c229376 | B2 IQ3 c196608 | B3 IQ3 c229376 |
|---|---|---|---|
| fit verdict / per-card buffers MiB | fits 26,892 / 25,300 | fits 29,005 / 29,674 | fits 29,558 / 29,892 |
| GTT peak MiB | 1,362 / 18 | 1,402 / 404 | 1,976 / 555 |
| VRAM peak MiB | 27,432 / 26,695 | 29,484 / 30,622 | 30,065 / 30,696 |
| 190k TTFT s | 346.4 | 803.0 | 1,062.6 |
| prefill t/s | 545.8 | 235.3 | 177.8 |
| decode t/s | 23.3 | 23.9 | 24.1 |
| per-4096 median / max s | 7.83 / 8.98 | 8.0 / 51.2 | 25.6 / 51.7 |
| slowdown onset | none | ~110k | ~77k |
| shape | PASS, walls 395/441/411/412 s | FAIL (pool 196,608 < 224k needed) | PASS, walls 1357/1441/1411/1412 s |
Reading (not a proven cause): IQ3 at 229,376 fits, passes the 190k probe and the full capacity shape without any GPU or kernel event, but it is about 3x slower to first token than IQ2_XS (B1) and 1.3x slower than IQ3 at 196k (B2); card1 VRAM runs at 99.97% of 30,704 MiB. Slowdown onset coincides with VRAM/GTT filling; no proof of cause from one run.
