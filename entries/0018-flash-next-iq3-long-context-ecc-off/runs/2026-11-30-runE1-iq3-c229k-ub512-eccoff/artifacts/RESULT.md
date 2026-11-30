# Run E1: UD-IQ3_XXS -c 229376 (service flags) -b 2048 -ub 512, localhost:8401, ECC OFF (GECC disabled)
Invariants: kernel 6.8.0-151, boot <boot-id-2>, guard baseline epoch 1796063557, lockup_timeout 2000,10000,2000,2000, ECC OFF (dmesg "GECC is disabled" both cards), VRAM total 32,752 MiB per card (card0 = 0000:01:00.0, card1 = 0000:02:00.0, vram_total_precheck.txt), build b12191-6ef57cca0, launch cmdline identical to B3 (cmdline.txt vs B3 cmdline.txt), launch env identical to B3 (invariants.txt). Not after a GPU hang on this boot.
Clock: launch 19:11:29Z, healthy 19:12:36Z (66.9 s), probe 19:13:05Z-19:18:50Z, shape 19:18:50Z-19:26:2xZ, server stopped 19:26:36Z (SIGTERM own pid, stopping file); 8401 closed, VRAM 17.2 MB baseline. Hard stop (21:41:29Z) not reached.

## Fit
fit_verdict post-load (fit_verdict_postload.out): `fits | B={0: 29557.81, 1: 29891.8} G={0: 1505.1, 1: 0.1} H=1505.20 failed_to_fit_warning=False` exit 0.
fit_verdict at end (fit_verdict_end.out): `fits | B={0: 29557.81, 1: 29891.8} G={0: 1525.1, 1: 5.1} H=1505.20 failed_to_fit_warning=False` exit 0.
Tool exit 0 stands; no by-hand rule needed. For reference per-card B <= 32,752 MiB with 2,860 / 2,994 MiB margin (30,704 limit in the tool: 1,146 / 812 MiB).
n_ctx_train = 262144 (server.log: "n_ctx_seq (229376) < n_ctx_train (262144)"). Per-slot context 229,376 (unified pool, props n_ctx_per_slot=229376, 4 slots).

## 190k probe: PASS
188,881 prompt tokens, 3/3 needles, TTFT 343.5 s, prefill 550.5 t/s, decode 26.3 t/s, wall 345.4 s. Post-checks all PASS.
Rate profile (batch_analysis_probe.txt, time per 4096 tokens): 0-25k 6.1 s, 25-50k 6.2, 50-75k 6.9, 75-100k 7.7, 100-125k 8.1, 125-150k 7.9, 150-175k 8.1, 175-200k 8.8 (max 8.9). Cumulative rate 680 t/s at 33k falling smoothly to 558 t/s at 180k. No jump or plateau; no onset of a step slowdown (B3: step at ~77k to 25-52 s per 4096).

## Shape (2x89k + 2x23k): PASS
C1-C5 all PASS (C1 last send 367.2 s before earliest end; C2 four busy slots seen in 89 polls; C3 224,237 tokens held; C4 cache_n 88993/89093/22811/23340, prompt_n 22 each; C5 0 purge lines, 8 slot selections). Walls s1 397.2 / s2 442.1 / s3 412.5 / s4 413.0 s; TTFT 139.1 / 340.6 / 362.5 / 410.1 s; max chunk gap 5.4 s (during other prefill). No evictions or slot errors.

## End checks
guard --since launch rc 0 (margin 50 C); kernel_events.txt empty; journal 0 ring timeout / DeviceLost / *ERROR*; no devcoredump; peers 30/30 OK; min MemAvailable 39.8 GiB. Request count: server saw 11 `new prompt,` lines, harness sent 11 (--sum-sent 11): match. (My first count_requests call used expect 12, copied from B3 where an aborted first probe added one; 12 is wrong for this run, 11 is right.)
Peaks (sampler.log, 30 s): VRAM 30,092 / 31,271 MiB (card1 over the old 30,704 limit, 1,481 MiB under 32,752), GTT 1,538 / 18 MiB. amd-smi (5 s): hotspot max 75/75 C, mem temp 64/62 C, power 253/252 W.
Load: VRAM after load 29,585 / 29,916 MiB (sampler t=19:12:32). Buffers: model 25,735 / 26,044, KV 1,785 each, RS 238 / 212, compute 1,799.9 / 1,850.9, Vulkan_Host H=1,505.2 MiB.

## Comparison B3 (ECC on) vs E1 (ECC off)
| metric | B3 | E1 |
|---|---|---|
| VRAM per card | 30,704 MiB | 32,752 MiB |
| fit verdict | fits (rc 0) B 29,558 / 29,892 | fits (rc 0) B 29,558 / 29,892 |
| GTT peak MiB | 1,976 / 555 | 1,538 / 18 |
| VRAM peak MiB | 30,065 / 30,696 | 30,092 / 31,271 |
| healthy after | 64.0 s | 66.9 s |
| 190k TTFT | 1,062.6 s | 343.5 s |
| prefill t/s | 177.8 | 550.5 |
| decode t/s | 24.1 | 26.3 |
| per-4096 median / max | 25.6 / 51.7 s | 7.75 / 8.9 s |
| slowdown onset | ~77k | none |
| shape | PASS, walls 1357/1441/1411/1412 s | PASS, walls 397/442/413/413 s |
| max chunk gap | 29.0 s | 5.4 s |
| peak temp hotspot / mem | 72 / 56 C | 75 / 64 C |
Reading (not a proven cause): with the identical model, flags, and build, the only change is ECC off (+2,048 MiB per card). B3's plateau coincided with VRAM/GTT filling; in E1 card1 used 31,271 MiB and GTT stayed small (card0 GTT 1,538 MiB was already flat before the probe). One run each.
