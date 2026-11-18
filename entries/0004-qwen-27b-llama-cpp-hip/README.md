---
title: Qwen3.8-27B on one V620 with llama.cpp HIP, with and without MTP
date: 2026-11-07
outcome: worked
hardware: v620x2-vm
tags: [qwen3.8-27b, q4_k_xl, llama.cpp, hip, mtp, speculative-decoding, v620, single-gpu, aider]
summary: On one V620 the 27B Q4_K_XL decoded 34.6 t/s with MTP (3 drafts) against 19.3 t/s plain at a 12k prompt (22.9 against 16.0 at 78k), and a long prefill in a neighbouring slot cut a concurrent decode to 0.14-0.38 t/s; use MTP, keep long prompts off a shared server, and note that the one aider run hit a time cap at 59 of 60 exercises (31 passed).
formerly: [E0004, E0005, E0013]
---

## Takeaway
Qwen3.8-27B Q4_K_XL fits on one 30 GiB V620 and decodes 19.3 t/s plain and 34.6 t/s with MTP (3 drafts) on a 12k prompt, and 16.0 against 22.9 t/s at 78k, so run it with MTP for a single stream. With several clients the gain is small (three warm streams: 35.3 t/s aggregate with MTP, 33.4 plain), with 3 or 4 cold streams the first tokens arrived at staggered times of 52 to 116 s (cause not examined), and a 40k prefill in a neighbouring slot cut the decoding stream to 0.14 to 0.38 t/s in every measured case, so do not mix long-prompt and interactive users on one server. The single aider run was stopped by a time cap with 59 of 60 exercises finished and 31 passed, so there is no full quality score.
Confidence: low to moderate; one operator, one machine, three requests per single-stream cell, one server launch per configuration, no repeats and no second-party check, and the plain and MTP figures come from different server launches (on the same card and day for the 12k pair).

## Setup
Hardware: [v620x2-vm](../../hardware/v620x2-vm.md); each server used one of the two cards (bus 02:00.0 or 01:00.0). Common to every row: model Qwen3.8-27B in UD-Q4_K_XL (one 17559178144-byte file), `-ngl 99` (all layers on the card), q8_0 K and V cache, flash attention on, `-fit off`, reasoning off, `-t 8 -tb 8`; benchmark requests sent at temperature 0. Except in the last row the multimodal projector was loaded into host memory (`--mmproj ... --no-mmproj-offload`).

| label | engine, build | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|
| plain-1slot | llama.cpp HIP, 70cf1e718b0e (upstream 186eab1cb plus one local patch commit) | `--spec-type none`; `-np 1 -c 196608` (78k run: `-c 98304`); default batch; card 02:00.0 | 1 | not recorded at run time; see hardware profile | none at run time (profile: after, 2026-11-10) |
| plain-3slot | same | `--spec-type none`; `-np 3 -c 294912` (shared pool); `-cram 8192 --ctx-checkpoints 4`; 400-token outputs; card 01:00.0 | 1 | same | same |
| mtp-1slot | same | `--spec-type draft-mtp --spec-draft-n-max 3`; `-np 1 -c 196608`; default batch (cell B) or `-b 4096 -ub 1024` (cell C; the 78k run uses `-c 98304 -b 4096 -ub 1024`); card 02:00.0 | 1 | same | same |
| mtp-2slot | same | MTP with 2 or 3 drafts; `-np 2 -c 196608 -cram 0`; default batch or `-b 4096 -ub 1024`; card 02:00.0 | 1 | same | same |
| mtp-3slot | same | MTP, 3 drafts; `-np 3 -c 196608 -b 4096 -ub 1024 -cram 8192 --ctx-checkpoints 4`; 400-token outputs; card 01:00.0 | 1 | same | same |
| mtp-ngram | same | `--spec-type ngram-mod,draft-mtp`, 3 drafts, `-b 4096 -ub 1024`, one slot; flag set inferred from the source folder name, not recorded | 1 | same | same |
| mtp-4slot-no-projector | llama.cpp HIP, 6ef57cca0890 (server b12191) | MTP, 3 drafts; no projector; `-np 4 -c 196608` (4 x 49152); `-b 4096 -ub 1024 -cram 0 --ctx-checkpoints 4 --temp 0`; card 02:00.0 | 1 | kernel 6.8.0-149 (first log line only); driver and HIP runtime not recorded | none at run time (profile: after, 2026-11-10) |

GPU memory in use after load, as amd-smi printed it (read as MiB): 23.19 GiB (plain-1slot, 12k run), 24.95 GiB (mtp-1slot, cell B), 25.49 GiB (cell C), 26.66 GiB (mtp-3slot) and 27.01 GiB at the last reading of mtp-4slot-no-projector, on a 30 GiB (30704 MiB) card ([runs/2026-11-07-single-stream-plain](runs/2026-11-07-single-stream-plain/environment.md), [runs/2026-11-07-single-stream-mtp](runs/2026-11-07-single-stream-mtp/environment.md), [runs/2026-11-08-gpu0-suite-mtp](runs/2026-11-08-gpu0-suite-mtp/run.md), [runs/2026-11-09-arm-a27](runs/2026-11-09-arm-a27/environment.md)). Commands are in [procedure.md](procedure.md).

## Results
Prompts are about 12k, 40k or 77.5k tokens, different for every request unless the row says warm (prompt prefix already cached). t/s is decoded tokens per second per stream; "aggregate" is all streams' tokens over the call's wall time including prefill. Ranges are minimum to maximum. Status `worked` means the cell ran to the end; no figure was checked by a second party.

| config | scenario | figures | status | source |
|---|---|---|---|---|
| plain-1slot | 12k cold, 3 requests | decode 19.35 t/s (19.33 to 19.35); prefill 431.8 t/s; first token 28.1 s | worked | runs/2026-11-07-single-stream-plain/results.jsonl (single12k_cold) |
| mtp-1slot | 12k cold, default batch, 3 requests | decode 34.58 t/s (33.93 to 34.69); prefill 417.7 t/s; first token 29.1 s; draft acceptance 0.60 | worked | runs/2026-11-07-single-stream-mtp/results.jsonl (single12k_cold, line 1) |
| mtp-1slot | 12k cold, `-b 4096 -ub 1024`, 3 requests | decode 34.53 t/s (33.97 to 34.72); prefill 423.8 t/s; first token 28.7 s; acceptance 0.60 | worked | same file (single12k_cold, line 2) |
| mtp-ngram | 12k cold, 3 requests in order on one server | decode 34.75, 41.08, 130.49 t/s (median 41.08); first token 28.7 s; acceptance 0.601, 0.604, 0.864; rises with run order, not a measured gain | worked | same file (single12k_cold_ngram_mod_mtp) |
| plain-1slot | 77.5k cold, 3 requests | decode 16.03 t/s (16.01 to 16.03); prefill 310.7 t/s; first token 250.2 s; card throttled in 40 of 48 monitor readings | worked | runs/2026-11-08-78k/results.jsonl (single78k_cold) |
| mtp-1slot | 77.5k cold, 3 requests | decode 22.89 t/s (22.71 to 26.49; the 26.49 row hit the 600-token limit); prefill 302.9 t/s; first token 256.7 s; acceptance 0.564; card throttled in 39 of 47 readings | worked | runs/2026-11-08-interference-and-78k/results.jsonl (single78k_cold) |
| plain-3slot | 12k cold, 3 requests, one stream | decode 18.70 t/s median, 19.38 then 18.70 then 18.08 in request order; first token 31.6 s | worked | runs/2026-11-08-gpu0-suite-plain/results.jsonl (single12k_cold) |
| mtp-3slot | 12k cold, 3 requests, one stream | decode 31.58 t/s median, 35.95 then 31.58 then 28.58 in request order; first token 32.3 s | worked | runs/2026-11-08-gpu0-suite-mtp/results.jsonl (single12k_cold) |
| plain-3slot | 3 cold streams, 2 calls | aggregate 8.43 t/s; per stream 7.62 t/s (4.48 to 13.50); first token 89.4 s (52.0 to 113.1) | worked | runs/2026-11-08-gpu0-suite-plain/results.jsonl (x3_cold) |
| mtp-3slot | 3 cold streams, 2 calls | aggregate 9.80 t/s; per stream 11.93 t/s (5.93 to 18.41); first token 88.7 s (52.2 to 100.4) | worked | runs/2026-11-08-gpu0-suite-mtp/results.jsonl (x3_cold) |
| mtp-3slot | 2 cold streams, 2 calls | aggregate 8.05 t/s; per stream 13.52 t/s (9.59 to 17.13); first token 67.6 s | worked | same file (x2_cold) |
| plain-3slot | 3 warm streams, 2 measured calls | aggregate 33.37 t/s; per stream 13.41 t/s; first token 5.5 s; about 11555 prompt tokens reused | worked | runs/2026-11-08-gpu0-suite-plain/results.jsonl (x3_warm) |
| mtp-3slot | 3 warm streams, 2 measured calls | aggregate 35.25 t/s; per stream 18.39 t/s; first token 10.5 s; about 11042 prompt tokens reused | worked | runs/2026-11-08-gpu0-suite-mtp/results.jsonl (x3_warm) |
| plain-3slot | 40k prefill in a second slot while stream 1 decodes, 1 pair | stream 1 decoded 0.14 t/s during the 170.4 s prefill (24 tokens), 2.71 t/s over its whole request; stream 2 then decoded 14.14 t/s | worked | same file (interference_2x40k_cold) |
| mtp-3slot | same, 1 pair | stream 1 0.24 t/s during the 165.7 s prefill, 2.85 t/s whole; stream 2 14.38 t/s | worked | runs/2026-11-08-gpu0-suite-mtp/results.jsonl (interference_2x40k_cold) |
| mtp-2slot | same, 4 settings (2 or 3 drafts, default or large batch), 2 seeds each | stream 1 decoded 0.18 to 0.38 t/s during a 131.9 to 189.5 s prefill (29 to 63 tokens), 2.43 to 3.28 t/s whole; stream 2 14.8 to 16.1 t/s | worked | runs/2026-11-08-interference-and-78k/results.jsonl (interference_2x40k_cold, lines 1 to 4) |
| mtp-4slot-no-projector | 4 cold streams, 3 calls | aggregate 11.5 t/s (11.5, 11.3, 11.5); per stream 9.2 t/s (4.8 to 20.3); first token 92.2 s (57.5 to 116.1) | worked | runs/2026-11-09-arm-a27/results.jsonl (x4_cold) |
| mtp-4slot-no-projector | 4 warm streams, 3 measured calls | aggregate 45.1 t/s median of 18.5, 45.9 and 45.1; per stream 17.5 t/s (14.1 to 20.0); first token 11.2 s (8.3 to 58.9); the 18.5 call took 79.8 s against 34 s | worked, one slow call | same file (x4_warm) |
| mtp-4slot-no-projector | aider subset of 60 exercises | whole-file edit format, 2 tries, 4 threads; 59 finished; 31 passed within two tries (52.5 percent of 59), 10 on the first try; 66 user asks, 1 error output; mean 344.8 s per exercise | aborted: the watcher stopped the container at 6027 s, one exercise unfinished | same file (aider_polyglot_subset60); runs/2026-11-09-arm-a27/artifacts/aider-per-exercise.tsv |

Not run for this entry: warm single-stream cells, four streams for the plain and the projector-loaded MTP configurations, aider for any configuration but the last, and OpenCode probes (see How we know).

## What went wrong
- **The aider run was cut off.** It was stopped by a wall-clock cap 6027 s after its start with go/pov, the only exercise still in progress, unfinished (the exercise was not drawn at random). The reason for the cap value is not recorded. The 52.5 percent is of 59 finished exercises, not a 60-exercise score. One request of 496424 tokens was rejected by the server as larger than its 49152-token slot.
- **A long prefill starves a decoding neighbour.** In all 10 measured overlap windows (1 plain, 1 three-slot MTP, 8 two-slot MTP from 4 settings with 2 seeds each) the first stream decoded between 0.14 and 0.38 t/s while the second prompt prefilled. The cause was not investigated; neither draft count nor batch setting removed it.
- **Cold multi-stream prefills are slow and staggered.** With 3 or 4 cold streams the first tokens arrived at different times between 52 and 116 s (a solo 12k cold prompt gave its first token at about 28 s) and the aggregate stayed at 8 to 12 t/s, below one MTP stream. The scheduling cause was not examined.
- **One warm four-stream call was slow.** Its prompt was cached, yet it took 79.8 s (18.5 t/s aggregate) while the next two took 34.0 and 34.1 s (45.9 and 45.1 t/s). The server log holds one 52.7 s step in that call; the cause was not investigated.
- **Rates fell from request to request in the three-slot suites.** Plain decode went 19.38, 18.70, 18.08 t/s and MTP 35.95, 31.58, 28.58 t/s across three back-to-back requests; the card was warming in the MTP suite. Five other servers had run on both cards until 5 min 14 s before the plain suite started. Cause not established, so the three-slot single-stream medians are not steady-state figures.
- **The card was power-throttled in the long runs.** The monitor read THROTTLED in 40 of 48 readings of the plain 78k run, in 167 of 201 readings of the loaded card in the MTP interference and 78k runs, and in 26 of 92 per-card readings over the whole four-slot run; the effect on any figure was not analysed. The 12k single-stream runs read 0 of 16 per cell.
- **Run-order effects with n-gram speculation.** In the mtp-ngram server, decode rose 34.75, 41.08, 130.49 t/s across three requests with rising acceptance; the source report says not to quote its median as a gain, and this was not confirmed further.
- **Gaps in the record.** The launch checks of the plain three-slot suite survive only as a transcript, because a later repeated check overwrote the run's own record. Kernel, driver and HIP runtime versions were not recorded for any run. A model download of about 60 MB/s and a checkpoint deletion ran on the disk during the first runs, and an 84 GB download during the two-slot overlap runs; the model was already on the GPU and no effect was tested. The server logs carry the warning "Flash Attention over K/V rows not supported, set to disabled" for the target and draft contexts; its effect was not examined.
- **A llama-bench call is not a result.** The 2026-11-07 plain run also holds a llama-bench output from a different binary without the server's projector and cache flags; no figure from it is used.

## How we know
- Figures are medians (or the stated values) of the saved client rows: 3 requests per single-stream cell, 2 measured calls per three-stream cell, 1 pair in the plain and MTP three-slot overlap cells, 3 calls in each four-stream cell. Nothing was repeated, and the order of runs was not randomised.
- The 12k single-stream, three-slot suite, 78k, four-stream and aider figures agree with the original analysis outputs of the runs; the two-slot overlap table was derived from the client rows alone ([runs/2026-11-08-interference-and-78k/artifacts/interference-rows.tsv](runs/2026-11-08-interference-and-78k/artifacts/interference-rows.tsv)).
- The plain-versus-MTP comparison is cleanest at 12k (same card, slot count, context and build, launched 15 min apart). At 78k the batch flags differ (plain default, MTP `-b 4096 -ub 1024`), though at 12k the batch setting did not change decode. The three-slot pair ran on the other card.
- The 4-slot no-projector run used a different build, `--temp 0` and no projector, so its figures are not compared with the others here.
- A quality report outside this repository describes six OpenCode probes run against the four-slot server from another machine; the outputs were not kept and no figure from them is used.
- Draft acceptance was 0.58 pooled over the three-slot suite and 0.57 to 0.58 in the four-slot run; it is the fraction of drafted tokens accepted.

## Sources
- Per run: `run.md`, `environment.md` and `results.jsonl` in [runs/2026-11-07-single-stream-plain](runs/2026-11-07-single-stream-plain/), [runs/2026-11-07-single-stream-mtp](runs/2026-11-07-single-stream-mtp/), [runs/2026-11-08-78k](runs/2026-11-08-78k/), [runs/2026-11-08-gpu0-suite-plain](runs/2026-11-08-gpu0-suite-plain/), [runs/2026-11-08-gpu0-suite-mtp](runs/2026-11-08-gpu0-suite-mtp/), [runs/2026-11-08-interference-and-78k](runs/2026-11-08-interference-and-78k/) and [runs/2026-11-09-arm-a27](runs/2026-11-09-arm-a27/); client rows, server logs and thermal logs are under each run's `artifacts/`.
- The n-gram cell's analysis, command line and times: runs/2026-11-07-single-stream-mtp/artifacts/cellD-ngram-mod/.
- Aider per-exercise results: runs/2026-11-09-arm-a27/artifacts/aider-per-exercise.tsv.
- Not published: the benchmark client, the thermal publisher, the guard script, the as-run launch wrappers and the prompt corpus; the launchers in `artifacts/` are parameterised copies. Commands: [procedure.md](procedure.md); cell names: [method/README.md](../../method/README.md).

## Corrections
- 2026-11-18: no figure above changed; a later night measured this model on llama.cpp HIP and Vulkan with one and two GPUs, and a long-prompt overlap on three of those configurations, in [0010](../0010-qwen-27b-llama-cpp-backend-and-gpu-count/).
