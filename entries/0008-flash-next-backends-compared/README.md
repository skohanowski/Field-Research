---
title: Flash-Next backends compared: llama.cpp HIP, llama.cpp Vulkan and Strata
date: 2026-11-09
outcome: partial
hardware: v620x2-vm
tags: [qwen3.8-flash-next, iq3_xxs, llama.cpp, hip, vulkan, strata, aider, throughput, comparison, aborted]
summary: In one night with one run each, llama.cpp Vulkan decoded fastest (31.9 t/s single-stream against 20.1 on HIP and 22.96 on Strata) and HIP had the fastest cold first token (9.1-9.3 s against 14.9 and 23.6 s); the three finished aider scores (40-43 of 60) cannot be ranked, and Strata reused no prompt cache, had its aider run aborted at 7 of 60 and failed twice to start.
formerly: [S0002, E0015, E0016, E0017, E0014]
---

## Takeaway
On two V620s, llama.cpp Vulkan decoded fastest for a single stream (31.9 t/s, against 20.1 on llama.cpp HIP and 22.96 on Strata) and for four warm streams (50.6 t/s aggregate against 46.0 to 46.7 on HIP). HIP was faster on a cold 12k-token prompt (first token 9.1 to 9.3 s against 14.9 on Vulkan and 23.6 on Strata) and on four cold streams (23.2 to 23.3 t/s aggregate against 17.4 on Vulkan and 14.7 on Strata). Use Vulkan for decode-heavy work on warm prompts, and HIP (with `HSA_ENABLE_SDMA=0`, see [0007](../0007-flash-next-hip-sdma/)) when cold long prompts or four cold streams matter more. Do not choose a backend on aider quality: the three finished runs (40, 41 and 43 of 60) cannot be ranked. Strata did not work well here: its warm cells reused no prompt cache, its aider run was aborted at 7 of 60 exercises, and it failed to start twice before the first successful launch.
Confidence: one operator, one run per configuration, in a fixed order over one night, every figure unverified; no run-to-run variation is measured, so small differences (the two HIP variants, the aider scores) are not shown to be real.

## Setup
Model for all four: Qwen3.8-Flash-Next, UD-IQ3_XXS (four GGUF shards, 77.9 GiB), both V620 cards used, layers split 1:1 (Strata: automatic split). Hardware: [v620x2-vm](../../hardware/v620x2-vm.md), a KVM guest with Linux 6.8.0-149-generic and amdgpu module 7.1.9.31600000; the HIP runtime version in use was not recorded. The environment was captured after the runs, on 2026-11-10, for every configuration. Commands are in [procedure.md](procedure.md).

| label | engine, build | flags that differ | kernel / driver / runtime | env captured |
|---|---|---|---|---|
| hip-ram-table | llama.cpp HIP, 6ef57cca0890d25e883a918bfc047ce42743434f (b12191) | `HSA_ENABLE_SDMA=0`, `--lazy-mode off`, embedding table forced into host RAM (`-ot per_layer_token_embd=CPU`) | 6.8.0-149 / amdgpu 7.1.9.31600000 / HIP version unknown | after, 2026-11-10 |
| vulkan | llama.cpp Vulkan, 6ef57cca0890d25e883a918bfc047ce42743434f (b12191) | `--lazy-mode on`, Vulkan devices `Vulkan0,Vulkan1` | 6.8.0-149 / amdgpu 7.1.9.31600000 / Mesa RADV 25.2.8 | after, 2026-11-10 |
| strata | Strata HIP engine 0.1.59.1, source commit unknown | automatic layer split, int8 KV cache, speculative drafting `--spec 4`, expert cache auto, embedding table read into RAM | 6.8.0-149 / amdgpu 7.1.9.31600000 / HIP version unknown | after, 2026-11-10 |
| hip-sdma-off | llama.cpp HIP, 6ef57cca0890d25e883a918bfc047ce42743434f (b12191) | `HSA_ENABLE_SDMA=0`, `--lazy-mode on` (table memory-mapped) | 6.8.0-149 / amdgpu 7.1.9.31600000 / HIP version unknown | after, 2026-11-10 |

GPU performance level (`power_dpm_force_performance_level`) of both cards: `auto` before and `manual` after a switch at about 2026-11-09 19:41Z, before the first launch, for all four configurations; the level selected during the runs was not recorded (`artifacts/clock-pin.txt` of each run).

Common llama.cpp flags: `-ngl 99 --split-mode layer --tensor-split 1,1 --load-mode none`, q8_0 KV cache, 4 slots of 49152 tokens, `--reasoning off`. Strata also used 4 slots of 49152 tokens. The hypervisor is KVM; its version and the GPU passthrough method were not captured. The model files were not re-hashed.

## Results
Cells (from [method/README.md](../../method/README.md)): `single12k_*` is one request with a 12k-token prompt, `x4_*` is four simultaneous such requests, "cold" means nothing is cached, "warm" means the prompt prefix should be reused from the cache. Figures are medians; first token is time to first token. All measured figures are unverified.

| scenario | config | figures | status | source |
|---|---|---|---|---|
| single stream, cold | hip-ram-table | first token 9.12 s; decode 20.1 t/s (19.99-20.24) | worked | runs/2026-11-09-matrix-hip-ram-table/results.jsonl (single12k_cold) |
| single stream, cold | vulkan | first token 14.86 s; decode 31.9 t/s (31.90-32.65) | worked | runs/2026-11-09-matrix-vulkan/results.jsonl (single12k_cold) |
| single stream, cold | strata | first token 23.6 s; decode 22.96 t/s (22.86-23.08); prompt 12004 tokens | worked | runs/2026-11-10-matrix-strata/results.jsonl (single12k_cold) |
| single stream, cold | hip-sdma-off | first token 9.27 s; decode 20.1 t/s (19.99-20.09) | worked | runs/2026-11-10-matrix-hip-sdma-off/results.jsonl (single12k_cold) |
| single stream, warm | hip-ram-table | first token 1.57 s; decode 19.9 t/s; 11040 prompt tokens reused | worked; 2 measured runs instead of 3 | runs/2026-11-09-matrix-hip-ram-table/results.jsonl (single12k_warm) |
| single stream, warm | vulkan | first token 2.19 s; decode 31.4 t/s; 11040 tokens reused | worked | runs/2026-11-09-matrix-vulkan/results.jsonl (single12k_warm) |
| single stream, warm | strata | first token 23.3 s; decode 22.99 t/s; 0 tokens reused | failed: no prompt cache reused, so this repeats the cold measurement | runs/2026-11-10-matrix-strata/results.jsonl (single12k_warm) |
| single stream, warm | hip-sdma-off | first token 1.56 s; decode 19.7 t/s; 11040 tokens reused | worked | runs/2026-11-10-matrix-hip-sdma-off/results.jsonl (single12k_warm) |
| four streams, cold | hip-ram-table | aggregate 23.3 t/s; 11.3 t/s per stream; first token 32.2 s | worked | runs/2026-11-09-matrix-hip-ram-table/results.jsonl (x4_cold) |
| four streams, cold | vulkan | aggregate 17.4 t/s; 11.3 t/s per stream; first token 50.5 s | worked | runs/2026-11-09-matrix-vulkan/results.jsonl (x4_cold) |
| four streams, cold | strata | aggregate 14.7 t/s; 8.4 t/s per stream (4.6-27.1); first token 58.7 s | worked | runs/2026-11-10-matrix-strata/results.jsonl (x4_cold) |
| four streams, cold | hip-sdma-off | aggregate 23.2 t/s; 10.7 t/s per stream; first token 30.8 s | worked | runs/2026-11-10-matrix-hip-sdma-off/results.jsonl (x4_cold) |
| four streams, warm | hip-ram-table | aggregate 46.7 t/s; 14.0 t/s per stream; first token 4.85 s | worked | runs/2026-11-09-matrix-hip-ram-table/results.jsonl (x4_warm) |
| four streams, warm | vulkan | aggregate 50.6 t/s; 17.5 t/s per stream; first token 7.91 s | worked | runs/2026-11-09-matrix-vulkan/results.jsonl (x4_warm) |
| four streams, warm | strata | aggregate 15.0 t/s; 8.6 t/s per stream; first token 57.7 s; 0 tokens reused | failed: no prompt cache reused, so this repeats the cold measurement | runs/2026-11-10-matrix-strata/results.jsonl (x4_warm) |
| four streams, warm | hip-sdma-off | aggregate 46.0 t/s; 13.6 t/s per stream; first token 4.87 s | worked | runs/2026-11-10-matrix-hip-sdma-off/results.jsonl (x4_warm) |
| aider subset of 60 | hip-ram-table | 41 passed within two tries, 22 on the first; 7423 s | worked | runs/2026-11-09-matrix-hip-ram-table/results.jsonl (aider_polyglot_subset60) |
| aider subset of 60 | vulkan | 43 passed, 23 on the first; 5373 s | worked | runs/2026-11-09-matrix-vulkan/results.jsonl (aider_polyglot_subset60) |
| aider subset of 60 | strata | no score: 7 of 60 finished, 3 passed, 0 on the first try; stopped at 11679 s | aborted: requests kept timing out and being retried without progress; stopped by hand | runs/2026-11-10-matrix-strata/results.jsonl (aider_polyglot_subset60) |
| aider subset of 60 | hip-sdma-off | 40 passed, 18 on the first; 6422 s | worked | runs/2026-11-10-matrix-hip-sdma-off/results.jsonl (aider_polyglot_subset60) |
| aider subset of 60 | hip-sdma-off, earlier run | 55 of 60 finished, 41 passed, 18 on the first | aborted: server segfault 110.2 min after launch (see What went wrong) | [0007 run.md](../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/run.md) |
| OpenCode probes | hip-ram-table | not run | not-run: planned; probe directory found empty, reason not recorded | runs/2026-11-09-matrix-hip-ram-table/results.jsonl (opencode_probes) |
| OpenCode probes | vulkan | not run | not-run: planned; probe directory found empty, reason not recorded | runs/2026-11-09-matrix-vulkan/results.jsonl (opencode_probes) |
| OpenCode probes | strata | not run | not-run: client and harness were not on the server machine | runs/2026-11-10-matrix-strata/results.jsonl (opencode_probes) |
| OpenCode probes | hip-sdma-off | not run | not-run: binary and harness were not on the server machine | runs/2026-11-10-matrix-hip-sdma-off/results.jsonl (opencode_probes) |
| server start | strata | 2 start attempts on 2026-11-09 before the successful launch | failed: both engine processes exited with code 2 (see What went wrong) | runs/2026-11-10-matrix-strata/artifacts/failed-starts-2026-11-09.txt |

Aider on the 55 exercises the earlier hip-sdma-off run finished, so the scores share one denominator (passed within two tries / on the first try): earlier hip-sdma-off run 41 / 18, hip-ram-table 38 / 19, vulkan 38 / 21, hip-sdma-off 35 / 16. Source: [0007 shared55-comparison.tsv](../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/artifacts/shared55-comparison.tsv). Strata has no such figure.

Host memory, resident set of the server at its last sampler reading: hip-ram-table 30.0 GiB (30721 MiB), vulkan 7.08 GiB, hip-sdma-off 8.90 GiB; Strata has no sampler log. Source: `artifacts/health-thermal.txt` of each run folder.

Derived from the medians above: Vulkan single-stream decode was about 1.6 times HIP's (31.9 against 20.1 t/s) and Strata's was about 1.14 times HIP's (22.96 against 20.1 t/s); four warm streams on Vulkan were 8 to 10 percent above HIP's aggregate. The two HIP variants were within 6 percent of each other on every timed median.

## What went wrong
- **Strata aider run aborted.** Stopped by hand 3 h 14 min 39 s after it started, with 7 of 60 exercises finished (3 passed on the second try, none on the first). The client log held 19 "provider timed out" messages; the server log recorded 73 completions ended by cancellation, 69 of them at 595 to 605 s. The operator's note calls it a livelock; the cause was not established. This run also had reasoning enabled on the server while the llama.cpp aider runs had it off, so even a finished run would not have been comparable. Evidence: `runs/2026-11-10-matrix-strata/artifacts/aider-aborted.txt`.
- **Strata warm cells did not reuse the cache.** `cache_n` was 0 on every measured row of both warm cells, so they are cold measurements and Strata has no warm figure. Seven requests in the engine log do show 12006 to 12012 prompt tokens reused with one token generated, so the engine can reuse an identical prompt; which client calls issued them was not identified. The llama.cpp configurations reused 11040 of about 12066 prompt tokens.
- **Strata failed to start twice.** On 2026-11-09 at 20:17:43Z the engine exited with code 2 and "a layer split across GPUs needs --expert-profile"; at 20:32:59Z, after adding `--expert-profile`, it exited with code 2 because the native pack "needs --native SHARD1, --spec T (T >= 2) and --prefill CHUNK". The launch that was measured (2026-11-10, 01:44:00Z) carried those options. See `runs/2026-11-10-matrix-strata/artifacts/failed-starts-2026-11-09.txt`.
- **Strata draft acceptance and spread.** In the single-stream cells about 0.11 of drafted tokens were accepted (0.106 cold, 0.111 "warm"); all 28 four-stream rows record no drafted tokens, and why is not recorded. Per-stream decode in the four-stream cells ranged from 4.6 to 27.1 t/s, which the data does not explain.
- **An earlier hip-sdma-off run crashed.** With the same command line as the hip-sdma-off run here (but before the GPU performance level of both cards was switched from `auto` to `manual`, so the two are not strictly the same configuration), the server died with a segfault in `libamdhip64` 110.2 min after launch, with 55 of 60 aider exercises finished; no core file or backtrace was captured and the cause was not established ([0007](../0007-flash-next-hip-sdma/)). No crash was observed in the four runs here, but the evidence stops at each run's last health reading, and the Vulkan and Strata launch records hold no core-file setting. One crash in one run and none in four others do not give a crash rate.
- **Two small deviations.** hip-ram-table's warm single-stream cell has two measured runs, not three. The Vulkan run mounted its own copy of the aider model-settings file.
- **Not a controlled comparison.** The engines differ in KV-cache type (Strata int8, llama.cpp q8_0), speculative drafting (Strata only), table handling and prompt sizing (Strata prompts were sized by a characters-per-token ratio and measured 12001 to 12012 tokens, llama.cpp 12064 to 12074), so a difference mixes several settings. The only single-setting contrast is the table placement between the two HIP runs, and it produced no measurable difference in the timed cells.
- **Order and time are confounded with configuration.** The runs went in a fixed order (hip-ram-table, vulkan, strata, hip-sdma-off) from the first launch at 21:26:04Z on 2026-11-09 to the last stop at 07:30:30Z on 2026-11-10, back to back with no rest between them. The GPU monitor's throttle field read THROTTLED in 9 of 82, 13 of 102, 10 of 148 and 8 of 100 per-GPU readings (hip-ram-table, vulkan, strata, hip-sdma-off); this was not analysed. Whether the GPU clocks were pinned during measurement is unverified.
- **Aider counts.** Aider wall time was shortest on Vulkan, but user asks differed between runs (111, 84 and 104), so it reflects the model's replies as well as server speed. The five exercises the earlier run did not finish were not drawn at random.

## How we know
- All figures are medians recomputed from the raw client rows (`artifacts/client-rows.jsonl` in each run folder) by the person who ran them, which is a cross-check, not verification. A spot check of the Vulkan cold single-stream rows against the raw benchmark output gave the same first-token and decode figures.
- The aider counts match each run's `artifacts/aider-per-exercise.tsv` (22, 23 and 18 first-try passes; 41, 43 and 40 within two tries); the shared-55 table is derived from per-exercise result files that are not copied here, and its outcomes are held in the 0007 file cited above.
- Each run's `run.md` lists what it did differently from the method and what was not recorded. The client, thermal publisher and original guard script are not in the repository, and the launchers are parameterised copies, so the cells cannot be repeated from this folder alone.
- Scope: one model and quantisation, 12k-token prompts, one two-GPU guest. Nothing here speaks for other prompt lengths, quantisations or hardware.

## Sources
- Each run folder under `runs/`: `run.md`, `environment.md`, `results.jsonl` and `artifacts/` (hip-ram-table, vulkan, strata, hip-sdma-off).
- The earlier hip-sdma-off run and the shared-55 outcomes are in [entry 0007](../0007-flash-next-hip-sdma/).
- Commands and settings per configuration: [procedure.md](procedure.md).

## Corrections
- 2026-11-18: no figure above changed; a later attempt to serve this Flash-Next file with MTP on llama.cpp Vulkan and HIP failed at load on both, in [0011](../0011-flash-next-mtp-llama-cpp/).
