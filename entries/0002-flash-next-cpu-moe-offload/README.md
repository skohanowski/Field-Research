---
title: Flash-Next with MoE experts on the CPU (llama.cpp HIP)
date: 2026-11-07
outcome: partial
hardware: v620x2-vm
tags: [qwen3.8-flash-next, iq3_xxs, q3_k_xl, llama.cpp, hip, n-cpu-moe, mmap, load-time, v620]
summary: With the expert tensors of 4 or 8 layers on the CPU, Flash-Next loads and serves with the default mmap path (loads of 183 s to 802.5 s, 12k decode 15.9 to 18.3 t/s), but the 21.1 to 21.3 t/s of full GPU offload with --load-mode none or dio was faster for a single stream (those two starts followed a guest reboot and no default-mode start was made after it, so the flag is not shown to be what made full offload load; entry 0003). Full offload with default SDMA hung on 2 of 3 servers under four concurrent cold streams, entry 0007.
formerly: [E0003, E0006, E0009]
---

## Takeaway
With the experts of 4 or 8 layers on the CPU, Flash-Next served on two V620s with the default mmap load, but at a cost (full-offload starts with the same default load did not become healthy in the time given, and what caused that stall is not established). IQ3_XXS with 8 CPU layers loaded in 183 to 274 s and decoded 16.25 t/s on a cold 12k prompt (13.73 t/s at 78k); with 4 CPU layers it decoded 18.34 t/s but took 802.5 s to load; Q3_K_XL with 8 CPU layers took 11 min 27 s to load and decoded 15.87 t/s. Full GPU offload with `--load-mode none` or `dio` decoded faster on the same cell definition (21.1 and 21.3 t/s, healthy in 57.7 and 35.4 s; entry [0003](../0003-flash-next-mmap-load-stall/)), but those two starts ran after a guest reboot and no default-mode start was made after it, so the flag is not separated from the fresh boot. Full offload with `--load-mode none` and SDMA at its default was not safe under four concurrent cold streams in entry [0007](../0007-flash-next-hip-sdma/): 2 of 3 fresh four-slot servers hung on their first cold four-stream call. No CPU-expert run was made with four streams, so that case is not compared here. Other failures: a stream that was decoding fell to 0.12 t/s while a second 40k-token prompt prefilled, and two four-slot Q3_K_XL starts in a different setup ran out of GPU memory.
Confidence: one operator, one server instance per configuration, three requests per cell, every figure unverified; no environment was captured at run time, and the page cache was already warm (about 43 GiB of model files) for the IQ3_XXS loads, so those load times are not cold-cache loads.

## Setup
| label | engine, build | model, quant | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| xxs-n8 | llama.cpp HIP, f7591a6a0 (build 12190) | Flash-Next UD-IQ3_XXS, 77.87 GiB | `--n-cpu-moe 8`; three servers: 1 slot 32768 ctx, 1 slot 98304 ctx, 2 slots 196608 ctx (`--kv-unified`) | 2 | not recorded for the run; see note | none at run; profile after, 2026-11-10 |
| xxs-n4 | llama.cpp HIP, f7591a6a0 (build 12190) | Flash-Next UD-IQ3_XXS, 77.87 GiB | `--n-cpu-moe 4`; 1 slot 32768 ctx | 2 | not recorded for the run; see note | none at run; profile after, 2026-11-10 |
| q3kxl-n8 | llama.cpp HIP, f7591a6a0 (build 12190) | Flash-Next UD-Q3_K_XL, 83.3 GiB | `--n-cpu-moe 8`; 1 slot 32768 ctx; `--fit on` (no effect with `-ngl 99`) | 2 | not recorded for the run; see note | none at run; profile after, 2026-11-10 |
| q3kxl-oom | llama.cpp HIP, 6ef57cca0 | Flash-Next UD-Q3_K_XL | `--n-cpu-moe 6` and `8`, `--load-mode none`, 4 slots, `-c 196608` | 2 | not recorded | none |

Common flags (first three rows): `-ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on`, default mmap load, `--spec-type none`, q8_0 KV cache, flash attention on, `-b 4096 -ub 1024`, SDMA left at its default (inferred from the launcher, not captured). `--lazy-mode on` memory-maps the 26.8 GiB per-layer embedding table and reads it on demand.
Hardware: [v620x2-vm](../../hardware/v620x2-vm.md), 2 x Radeon Pro V620 (30704 MiB each), Threadripper PRO 3945WX, 47593 MiB host memory visible to the server. The runs recorded no kernel, driver, ROCm or hypervisor version; the profile, captured later (2026-11-10) and assumed not shown to match, lists Linux 6.8.0-149-generic, amdgpu 7.1.9.31600000 and a KVM guest. The compiler was GNU 13.3.0. Commands: [procedure.md](procedure.md).

## Results
Cold means new prompts with the prompt cache off; the first request after each load also reads embedding pages from disk. Medians are over 3 requests; ranges in brackets.

| config | scenario | figures | status | source |
|---|---|---|---|---|
| xxs-n8 | load, 3 servers | healthy after 215 s (32768 ctx), 274 s (98304 ctx), 183 s (196608 ctx, 2 slots); about 43 GiB of file pages cached at launch | worked | runs/2026-11-08-three-suites/results.jsonl (single12k_cold, single78k_cold, interference_2x40k_cold: load_to_healthy_s) |
| xxs-n8 | 12k prompt, 1 stream | decode 16.25 t/s [16.04 to 16.39]; prefill 664.9 t/s [408.8 to 678.4]; first token 18.17 s [17.81 to 29.54] | worked | runs/2026-11-08-three-suites/results.jsonl (single12k_cold) |
| xxs-n8 | 78k prompt, 1 stream | decode 13.73 t/s [13.48 to 13.88]; prefill 472.35 t/s [428.4 to 472.5]; first token 164.24 s [164.19 to 181.07] | worked | runs/2026-11-08-three-suites/results.jsonl (single78k_cold) |
| xxs-n8 | 2 x 40k prompts, second starts when the first emits its first token (2 seeds) | first stream decoded 0.115 and 0.125 t/s during the 104.12 s the second prefilled (0.12 to 0.13 t/s); 3.61 and 3.65 t/s over its whole decode; second stream decoded 11.67 and 12.13 t/s | worked, with the slowdown described under What went wrong | runs/2026-11-08-three-suites/results.jsonl (interference_2x40k_cold) |
| xxs-n4 | load | healthy after 802.5 s; 286.45 GB read from disk by the first sample after healthy (3.43 times the 83.6 GB model size); 4758 kernel SVM-mapping-failed messages during the load; 42.87 GiB cached at launch | worked | runs/2026-11-08-cold-12k/results.jsonl (server_load) |
| xxs-n4 | 12k prompt, 1 stream | decode 18.34 t/s [18.18 to 18.46]; prefill 743.2 t/s [515.0 to 743.5]; first token 16.265 s [16.253 to 23.462] | worked | runs/2026-11-08-cold-12k/results.jsonl (single12k_cold) |
| xxs-n4 | exact repeat of the seed-0 prompt | first token 0.173 s, decode 18.71 t/s, 12064 of 12068 prompt tokens from the prompt cache (diagnostic, not a warm cell) | worked | runs/2026-11-08-cold-12k/results.jsonl (single12k_exact_repeat) |
| q3kxl-n8 | load | model loaded 11 min 27 s after process start (log clock); loader warned that CPU tensor overrides with mmap are slower than `--load-mode none` | worked | runs/2026-11-07-cold-12k/artifacts/server.log (lines 5 and 9); run.md |
| q3kxl-n8 | 12k prompt, 1 stream | decode 15.87 t/s [15.53 to 15.99]; prefill 674.3 t/s [368.8 to 674.6]; first token 17.92 s [17.92 to 32.75] | worked | runs/2026-11-07-cold-12k/results.jsonl (single12k_cold) |
| q3kxl-oom | 2 starts of 2026-11-09 (`--n-cpu-moe 6` at 08:17:34, `8` at 08:32:41) | both stopped with `cudaMalloc failed: out of memory` for a 1002.15 MiB compute buffer on GPU 1 before the server reported ready | failed: out of memory | runs/2026-11-07-cold-12k/artifacts/other-setup-oom.txt |
| xxs-n4 | an earlier start of the same flags (2026-11-08, 01:52) | stopped by hand after 2.4 min, before healthy, on a rule that stops a start when kernel SVM messages pass a threshold; a later start of the same flags became healthy (row above) | aborted | runs/2026-11-08-three-suites/run.md |
| all | warm single stream, four streams, aider subset, OpenCode probes | not run; the servers had one or two slots, and no other reason is recorded | not-run | runs/*/run.md |
| full offload, for comparison | 12k prompt, 1 stream, same cell definition (different boot and page-cache state) | decode 21.1 t/s (`--load-mode none`) and 21.3 t/s (`dio`); healthy after 57.7 s and 35.4 s; both starts ran after a guest reboot and no default-mode start was made after it | worked | entry [0003](../0003-flash-next-mmap-load-stall/) |

## What went wrong
- **Slow loads.** The 4-layer start took 802.5 s to become healthy while reading 286.45 GB from disk, 3.43 times the model size. The Q3_K_XL start took 11 min 27 s. The 8-layer IQ3_XXS starts took 183 to 274 s. These differ in more than the layer count (quantisation, context, slots and page-cache history), so the load times are not a clean comparison. The cause of the slow loads was not established.
- **Starts stopped before healthy.** A 4-layer start on 2026-11-08 was stopped after 2.4 min by a stop rule on kernel SVM messages; the same flags later became healthy at 13.4 min. Starts without `--n-cpu-moe` (full offload, default mmap) did not become healthy in 10.6 to about 30 min; that case is entry [0003](../0003-flash-next-mmap-load-stall/). In this entry nothing shows that `--n-cpu-moe` alone made the difference.
- **Kernel SVM messages.** Every load logged `amdgpu: SVM mapping failed, exceeds resident system memory limit`: 867 in each of the three 8-layer starts (an identical total that is unexplained; the kernel-log excerpts were not kept), 4758 in the 4-layer start, and at least 3276 in the Q3_K_XL start (the dump was capped, so the true count is unknown). All of these starts became healthy, so the count did not predict failure. The operator's report said the Q3_K_XL start logged none; the retained dump contradicts that.
- **First request after load is slowest.** Seed 0 of each cold cell had the lowest prefill rate (368.8 to 515.0 t/s at 12k against 664.9 to 743.5 for the other seeds) and read 2.86 to 6.52 GB from disk during the request, against at most 0.06 GB for later seeds. The coincidence is observed; the mechanism was not isolated.
- **Decode next to another stream's prefill.** With two slots, the first stream decoded 0.115 and 0.125 t/s while the second stream prefilled a 40k-token prompt (104.12 s), against 11.67 and 12.13 t/s for the second stream once it decoded. Two seeds on one server; the cause was not investigated.
- **Out of memory in a different setup.** Two four-slot UD-Q3_K_XL starts (other build `6ef57cca0`, `--load-mode none`, `-c 196608`) failed while reserving compute buffers. Whether the slots and context, the load mode or the build caused it was not tested.
- **One throttle reading.** One of 36 per-GPU readings in the 4-layer run read THROTTLED (seed 0, GPU 1, 245 W); the operator's report said no throttling occurred. The effect was not analysed.

## How we know
- Every figure comes from the client rows and server logs in `runs/*/artifacts/`. The client-row files of all three runs were compared against the raw results and match. This is a cross-check, not verification by a second party.
- Single instance per configuration and three requests per cell: no run-to-run variation is measured, and ranges are min to max.
- The 12k, 78k and interference cells ran on different servers (context 32768, 98304, 196608; 1, 1, 2 slots), so decode at 12k against 78k compares two server instances. All runs used 1 or 2 slots of 32768 to 196608 tokens, not the method's four slots of 49152, so they are not comparable with four-slot entries.
- The 4-layer against 8-layer comparison is indicative only: each is one instance, page-cache history differs, and seeds 1 and 2 of the 4-layer run followed an exact repeat of seed 0.
- The Q3_K_XL run followed a stalled start of the same model 31 minutes earlier; its page-cache state, tensor placement (default log verbosity), kernel, driver and ROCm versions were not recorded. A figure of about 6.6 GB read during its first request is not used because its file was not kept.
- For IQ3_XXS, the 7700 MiB host buffer of the 8-layer start equals 8 x 962.5 MiB and the 3850 MiB buffer of the 4-layer start equals 4 x 962.5 MiB, consistent with the expert tensors of 8 and 4 layers; the log does not label them.
- Benchmark client, thermal publisher and monitor scripts are not in the repository; the launchers are parameterised copies. Model files were not hashed. No output-quality measurement exists for these configurations.
- Memory keys in the `results.jsonl` files are GiB; the conversions from the stored MB and MiB readings are in the run.md files of `2026-11-08-three-suites` and `2026-11-08-cold-12k`.

## Sources
- Runs: [2026-11-07-cold-12k](runs/2026-11-07-cold-12k/) (q3kxl-n8, plus the out-of-memory record in its artifacts), [2026-11-08-three-suites](runs/2026-11-08-three-suites/) (xxs-n8), [2026-11-08-cold-12k](runs/2026-11-08-cold-12k/) (xxs-n4); each holds run.md, environment.md, results.jsonl and artifacts.
- Commands: [procedure.md](procedure.md).
- Full-offload figures cited for comparison: entry [0003](../0003-flash-next-mmap-load-stall/).

## Corrections
- 2026-11-17: memory keys in results.jsonl were renamed to `_gib` with converted values: `vram_mb_after_gpu0/1` to `vram_gib_after_gpu0/1` (three-suites, divided by 1024); `rocm0_model_buffer_mib`, `rocm1_model_buffer_mib`, `cpu_mapped_embedding_table_mib`, `cpu_mapped_moe_mib`, `cpu_mapped_other_mib` to the same names ending `_gib` (cold-12k, divided by 1024). `rss_gib_after` values were checked against the raw `/proc` readings and are GiB. Placeholder `not-run` rows were dropped from all three files.
