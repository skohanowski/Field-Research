# Run E2: UD-IQ3_XXS -c 262144 (service flags) -b 2048 -ub 512, localhost:8401, ECC OFF (GECC disabled)
Invariants: kernel 6.8.0-151, boot <boot-id-2>, guard baseline epoch 1796063557, lockup_timeout 2000,10000,2000,2000, ECC OFF (journal "GECC is disabled" both cards, gecc_lines.txt), VRAM total 32,752 MiB per card (card0 = 0000:01:00.0, card1 = 0000:02:00.0), build b12191-6ef57cca0. Launch env and cmdline identical to E1 except CTX=262144 (-c 262144). Not after a GPU hang on this boot.
Clock: launch 19:29:10Z, healthy 19:30:47Z (96.8 s), 255k probe 19:31:1xZ-19:43:xxZ, 190k probe 19:43:4xZ-19:48:4xZ, shape 19:48:50Z-19:56:2xZ, server stopped 19:56:48Z (SIGTERM own pid, stopping file). 8401 closed, VRAM 17.2 MB baseline both cards, no llama-server/probe left. Hard stop (22:19:10Z) not reached.
Probe commands: B5's 255k and shape commands with only the alias, paths, pid, launch epoch changed, plus --deadline-epoch 1796131800 (B5's 1796045400 is 13:30Z today, already past; E1 used 1796131800). 190k command is E1's exact one.

## Fit
Post-load (fit_verdict_postload.out, rc 1): `OVER VRAM (spills to GTT): card 1 buffers 30780.27 MiB > 30704 MiB | B={0: 29967.07, 1: 30780.27} G={0: 1640.1, 1: 0.1} H=1640.70 failed_to_fit_warning=False` exit 1.
End (fit_verdict_end.out, rc 1): `OVER VRAM (spills to GTT): card 1 buffers 30780.27 MiB > 30704 MiB | B={0: 29967.07, 1: 30780.27} G={0: 1660.1, 1: 491.1} H=1640.70 failed_to_fit_warning=False` exit 1.
ECC_OFF_PLAN step 6 conditions: only cause is `card N buffers X MiB > 30704 MiB` (no GTT rise cause); no `also unverified:` text; B and G present for both cards; G within limits (1660.1 <= 1536+1640.7; 491.1 <= same; sum 2151.2 <= 3072+1640.7); per-card B <= new VRAM.
fit (by hand, new VRAM card0 32752 MiB / card1 32752 MiB, from vram_total_precheck.txt, card0 = 0000:01:00.0, card1 = 0000:02:00.0): B0=29967.07 B1=30780.27, G0=1660.1 G1=491.1, H=1640.70 (end values; post-load G0=1640.1 G1=0.1). verdict line: tool OVER on the 30704 limit only, by-hand fit as above. Margin: card0 2,785 MiB, card1 1,972 MiB on buffers. Server's own memory breakdown at exit (server.log tail): card1 free 135 MiB.
No failed-to-fit warning; model loaded normally.
n_ctx_train = 262144; n_ctx_seq = 262144; 4 slots, unified.
Load: VRAM after load (sampler 19:30:43) 29,994 / 30,805 MiB, GTT 1,653 / 13 MiB. Buffers: model 25,735 / 26,044, KV 2,040 each, RS 238 / 212, compute 1,954.1 / 2,484.3, Vulkan_Host H=1,640.7 MiB.

## 255k probe: PASS (correct, but slowdown present)
254,894 prompt tokens, 3/3 needles, finish stop, TTFT 705.2 s, prefill 361.7 t/s, decode 24.0 t/s, wall 707.5 s, max chunk gap 0.06 s. Post-checks PASS.
Per-4096 profile (batch_analysis_probe.txt plus 200k+ bins): median 7.94 s, max 35.6 s. 0-212k smooth 6.1 -> 9.1 s (max 9.1). Slowdown begins between 212,992 tokens (t=393.8 s) and 215,040 (t=410.6 s): a 2048 step jumps from ~4.4 s to 16.8 s; from there ~30 s per 4096 (median 30.0 s for 225-250k, max 35.6 s), about 3.3x, until the end at 254,890. No hang, no error.

## 190k probe (E1's exact command, run second in the same launch): PASS
188,881 prompt tokens, 3/3 needles, cached_tokens 0, TTFT 305.0 s, prefill 620.0 t/s, decode 23.9 t/s, wall 307.1 s. Per-4096 median 6.87 s, max 8.0 s, smooth 5.1 -> 8.0 s, no slowdown. (Faster than E1's 343.5 s at 229k; one run each, cause not determined.)

## Shape (2x89k + 2x23k): PASS
C1-C5 all PASS (C1 last send 362.9 s before earliest end; C2 88 polls with four busy slots; C3 224,237 tokens held; C4 cache_n 88993/89093/22811/23340, prompt_n 22 each; C5 0 purge lines, 8 slot selections). Walls s1 392.9 / s2 436.4 / s3 406.9 / s4 407.4 s; TTFT 138.4 / 338.0 / 358.4 / 404.3 s; max chunk gap 5.4 / 5.0 / 5.0 / 0.08 s. No evictions or slot errors.

## End checks
guard --since launch rc 0 (mem 37G, margin 50 C); kernel_events.txt empty; journal 0 ring timeout / DeviceLost / *ERROR* / wedged; peers 55/55 OK; min MemAvailable 37.2 GiB (sampler min 39,049,752 kB). Request count: 13 `new prompt,` lines in server.log, harness sent 13 (--sum-sent 13): match (255k probe+follow-up 2, 190k probe+follow-up 2, shape 9). My first count call used expect 11 (E1's number) and printed MISMATCH; 13 is the right figure for two probes.
Peaks (sampler.log, 30 s): VRAM 30,562 / 32,616 MiB (card1 only 136 MiB under 32,752), GTT 1,673 / 504 MiB (card1 GTT rose from 13 to ~504 MiB during the last ~45k tokens of the 255k probe, was back at 16 MiB by 19:43:17Z). amd-smi (5 s): hotspot max 75 / 76 C, mem temp 64 / 64 C, power 252 / 253 W.

## Comparison E1 vs E2 vs B5
| metric | E1 IQ3 c229376 ECC off | E2 IQ3 c262144 ECC off | B5 Q2_K_XL c262144 ECC on |
|---|---|---|---|
| VRAM per card | 32,752 | 32,752 | 30,704 |
| buffers B MiB (post-load) | 29,558 / 29,892 | 29,967 / 30,780 | 28,552 / 28,513 |
| fit verdict | tool fits rc 0 | tool OVER rc 1 (30,704 limit); by-hand fit | tool fits rc 0 |
| healthy after | 66.9 s | 96.8 s | 65.6 s |
| VRAM peak MiB | 30,092 / 31,271 | 30,562 / 32,616 | 29,201 / 30,196 |
| GTT peak MiB | 1,538 / 18 | 1,673 / 504 | 1,498 / 517 |
| near-full probe | none (190k only) | 254,894 tok | 254,894 tok |
| 255k TTFT / prefill / decode | n/a | 705.2 s / 361.7 / 24.0 | 565.7 s / 451.0 / 22.0 |
| 255k per-4096 median / max | n/a | 7.94 / 35.6 s | 7.69 / 33.5 s |
| 255k slowdown onset | n/a | ~213k tokens (to ~30 s per 4096) | ~237k tokens (to ~27-33 s per 4096) |
| 190k TTFT / prefill / decode | 343.5 s / 550.5 / 26.3 | 305.0 s / 620.0 / 23.9 | (B4 229k run: 337.7 s / 559.9 / 23.7; no 190k in B5) |
| 190k per-4096 median / max | 7.75 / 8.9 s | 6.87 / 8.0 s | n/a |
| shape walls s | 397/442/413/413 | 393/436/407/407 | 1344/1423/1393/1394 |
| shape max chunk gap s | 5.4 | 5.4 | 29.0 |
| peak hotspot / mem temp C | 75 / 64 | 76 / 64 | 74 / 64 |
Reading (not a proven cause): at c262144 the card1 compute buffer is 2,484 MiB (E1 1,851), the same as B5; card1 VRAM reached 32,616 of 32,752 MiB and card1 GTT appeared (~500 MiB) in the last stretch of the 255k probe, as in B5 (517 MiB). In B5 and E2 the slowdown began when card1 was within a few hundred MiB of full. The 190k probe and the shape at this context were not slowed. One run each.
