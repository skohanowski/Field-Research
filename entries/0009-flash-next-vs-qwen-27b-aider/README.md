---
title: Flash-Next versus Qwen3.8-27B on an aider subset
date: 2026-11-10
outcome: unresolved
hardware: v620x2-vm
tags: [qwen3.8-flash-next, qwen3.8-27b, iq3_xxs, q4_k_xl, llama.cpp, hip, aider, quality, mtp, sdma, comparison]
summary: Flash-Next passed more exercises of a 60-exercise aider subset than Qwen3.8-27B in every pairing (35 against 29 of 48, 35 against 25 of 43), but every paired run stopped before 60, the only repeat of a configuration (SDMA off) differed by six passes on the same 55 exercises, as large as the model gaps, and only one post-hoc pairing has p below 0.05, so the comparison is inconclusive.
formerly: [S0001]
---

## Takeaway
On this rig, single runs of Flash-Next (UD-IQ3_XXS on two GPUs) passed more exercises of a 60-exercise aider subset than one run of Qwen3.8-27B (UD-Q4_K_XL on one GPU with MTP) in every pairing: 35 against 29 of the 48 exercises that two runs both finished, and 35 against 25 of the 43 that three runs finished. That is inconclusive: the one repeat (the SDMA-off rerun, which also had a GPU performance-level change) scored 35 against 41 for the earlier run on the same 55 exercises, a gap of six passes, as large as the 6 to 10 pass gaps between models. Also, every paired run stopped before finishing 60 exercises, and only one of four tests is below p 0.05 (0.006, on a subset defined by what the runs happened to finish). If you try Flash-Next with llama.cpp HIP for aider-style work, set `HSA_ENABLE_SDMA=0`: the two runs with SDMA at its default stopped at 0 and 49 of 60 exercises, while the two SDMA-off runs reached 55 (then a segfault) and 60.
Confidence: low. One operator, one run per configuration except one repeat of SDMA off, every figure unverified; the models differ in quantisation, GPU count and drafting, so a gap cannot be credited to the model alone.

## Setup
All runs: llama.cpp HIP, source commit `6ef57cca0890d25e883a918bfc047ce42743434f` (server build `b12191-6ef57cca0`), one binary; hardware profile [v620x2-vm](../../hardware/v620x2-vm.md). The environments of the 2026-11-09 runs were not captured by the capture script; their files hold only what each run recorded, and the guest is assumed to be the one captured on 2026-11-10.

| label | model and quant | flags that differ | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|
| flash-sdma-on | Flash-Next UD-IQ3_XXS | `HSA_ENABLE_SDMA` not set (inferred from the launcher; not captured from the process) | 2 | kernel 6.8.0-149 (log line truncated); amdgpu DRM 3.65.0; HIP runtime not recorded | at run, fragments only |
| flash-sdma-off (earlier run) | same | `HSA_ENABLE_SDMA=0` | 2 | same kernel and driver; HIP runtime `libamdhip64.so.7.16.26385` (named in the crash line) | at run, fragments only |
| flash-sdma-off (rerun) | same | `HSA_ENABLE_SDMA=0`; GPU performance level set to `manual` before this run (level used not recorded) | 2 | kernel 6.8.0-149-generic; amdgpu module 7.1.9.31600000; ROCm 10.1.0; HIP runtime not recorded | after, 2026-11-10 |
| qwen-27b | Qwen3.8-27B UD-Q4_K_XL | `--spec-type draft-mtp --spec-draft-n-max 3 -fit off`, no `--lazy-mode`; `HIP_VISIBLE_DEVICES=1`; `HSA_ENABLE_SDMA` not set (inferred) | 1 | kernel 6.8.0-149 (log line truncated); driver and runtime not recorded | at run, fragments only |

Hypervisor: KVM guest (read in the 2026-11-10 snapshot; not captured for the earlier runs).
Common flags: `-np 4 -c 196608` (4 slots of 49152 tokens), `-b 4096 -ub 1024 -t 8 -tb 8`, q8_0 KV cache, flash attention, `--temp 0`, reasoning off. Flash-Next adds `-ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none`.
Aider: harness commit `5dc9490`, `--edit-format whole --tries 2 --threads 4`, the fixed 60-exercise subset (10 each of C++, Go, Java, JavaScript, Python, Rust), no repository map, no streaming. The benchmark exercise-set commit was not verified and the model files were not re-hashed.

## Results
Aider, each run on its own finished set. Passes are within two tries, first-try passes in parentheses.

| config | figures | status | source |
|---|---|---|---|
| flash-sdma-on, first attempt | 0 of 60 finished | aborted: server made no progress about 21 s into the run; container stopped by hand after 1431 s | [results.jsonl](../0007-flash-next-hip-sdma/runs/2026-11-09-first-attempt/results.jsonl) (aider_polyglot_subset60) |
| flash-sdma-on, second attempt | 35 (20) of 49 finished; 704 s per exercise (mean) | aborted: no exercise finished in the last 27 min; watchdog stop at 10689 s | [results.jsonl](../0007-flash-next-hip-sdma/runs/2026-11-09-second-attempt/results.jsonl) (aider_polyglot_subset60) |
| flash-sdma-off, earlier run | 41 (18) of 55 finished; 422 s per exercise | aborted: server segfault 110.2 min after launch | [results.jsonl](../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/results.jsonl) (aider_polyglot_subset60) |
| flash-sdma-off, rerun | 40 (18) of 60 finished; 413 s per exercise | worked (unverified); container exit 0 | [results.jsonl](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/results.jsonl) (aider_polyglot_subset60) |
| qwen-27b | 31 (10) of 59 finished; 345 s per exercise | aborted: time cap, go/pov unfinished; cap value not recorded | [results.jsonl](../0004-qwen-27b-llama-cpp-hip/runs/2026-11-09-arm-a27/results.jsonl) (aider_polyglot_subset60) |

Aider on exercises that the compared runs all finished (unfinished exercises are not counted as failures). The rerun is left out: no figure for it on these sets exists in the run files.

| exercise set | flash-sdma-on | flash-sdma-off (earlier) | qwen-27b | source |
|---|---|---|---|---|
| 48 shared by flash-sdma-on and qwen-27b | 35 (20); 672 s per exercise | not comparable (5 of the 48 unfinished) | 29 (10); 316 s | [compare_aider-output.txt](artifacts/compare_aider-output.txt) |
| 43 shared by all three | 31 (18); 634 s | 35 (15); 274 s | 25 (9); 289 s | [compare_aider-output.txt](artifacts/compare_aider-output.txt) |

Exact two-sided McNemar tests on the discordant exercises (first run passes and second fails : second passes and first fails), unadjusted for four overlapping tests:

| pairing | exercises | split | p | source |
|---|---|---|---|---|
| flash-sdma-on against qwen-27b | 48 | 9 : 3 | 0.146 | [compare_aider-output.txt](artifacts/compare_aider-output.txt) |
| flash-sdma-on against qwen-27b | 43 | 8 : 2 | 0.109 | same |
| flash-sdma-off (earlier) against qwen-27b | 43 | 11 : 1 | 0.006 (0.019 multiplied by 3 for the three pairings on these 43) | same |
| flash-sdma-off (earlier) against flash-sdma-on | 43 | 5 : 1 | 0.219 | same |

By language, Go, Java and Python favour Flash-Next in both subsets, JavaScript is level on the 48 and favours Flash-Next on the 43, and C++ and Rust are level or reversed; each cell holds 4 to 10 exercises, so no language effect can be read from it (counts in [compare_aider-output.txt](artifacts/compare_aider-output.txt)).

Four simultaneous requests of about 12000 tokens, 400 output tokens, three seeds (cold; warm excludes a primer seed). Per-stream decode (t/s) / aggregate (t/s) / first-token median (s):

| config | x4_cold | x4_warm | status | source |
|---|---|---|---|---|
| flash-sdma-on, first attempt | 5.04 / 7.19 / 126.4 (long steps; share of stall unknown) | 14.4 / 47.1 / 5.38 | worked (unverified) | [results.jsonl](../0007-flash-next-hip-sdma/runs/2026-11-09-first-attempt/results.jsonl) (x4_cold, x4_warm) |
| flash-sdma-off, earlier run | 10.9 / 23.0 / 31.2 | 13.8 / 47.0 / 4.85 | worked (unverified) | [results.jsonl](../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/results.jsonl) (x4_cold, x4_warm) |
| flash-sdma-off, rerun | 10.7 / 23.2 / 30.8 | 13.6 / 46.0 / 4.87 | worked (unverified) | [results.jsonl](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/results.jsonl) (x4_cold, x4_warm) |
| qwen-27b | 9.2 / 11.5 / 92.2 | 17.5 / 45.1 / 11.2 (seed 1 had a 52.7 s server step) | worked (unverified) | [results.jsonl](../0004-qwen-27b-llama-cpp-hip/runs/2026-11-09-arm-a27/results.jsonl) (x4_cold, x4_warm) |

First-token values are pooled-row medians, except the rerun, which is the median of rows. Not compared: single-stream speed (no single-stream figure exists for qwen-27b or the SDMA-on runs in these runs) and agent probes (no OpenCode probe was run in these runs; an outside report describes six probes against the qwen-27b server, outputs not kept, and none against Flash-Next).

## What went wrong
- **Flash-Next with SDMA at its default.** First attempt: 0 of 60 exercises finished; the server's main thread logged nothing after about 21 s of the aider run, and 49 readings over about 20 min showed no recovery. Second attempt: 49 of 60 finished, then none in the last 27 min until a watchdog stopped the run. The cause is not established; see [entry 0007](../0007-flash-next-hip-sdma/) for the counts of what hung and what did not.
- **Flash-Next with SDMA off, earlier run.** 55 of 60 finished, then the server segfaulted in `libamdhip64.so.7.16.26385`. It is one crash in one run, so nothing is inferred about how often it happens.
- **Qwen3.8-27B.** The aider run was stopped by a time cap with 59 of 60 finished; the cap's value is not recorded. One warm four-stream call took 79.8 s against 34.0 and 34.1 s for the other two; the server log holds a single 52.7 s step in it, cause undetermined.
- **Flash-Next UD-Q3_K_XL could not be compared.** Two four-slot starts (`--n-cpu-moe` 6 and 8, `--load-mode none`) ran out of GPU memory on device 1 reserving 1002.15 MiB of compute buffer ([evidence](../0002-flash-next-cpu-moe-offload/runs/2026-11-07-cold-12k/artifacts/other-setup-oom.txt)). No aider result exists for it, so only IQ3_XXS is compared.

## How we know
- **Different things are compared.** Flash-Next ran on two GPUs without speculation; Qwen3.8-27B ran on one GPU with MTP drafting and a different quantisation. A difference mixes model, quantisation, GPU count and drafting.
- **Unequal exercise sets.** The runs finished 49, 55, 59 and 60 exercises, so scores are compared only on exercises that all compared runs finished. The 43 and 48 sets are defined by what each run happened to finish, not drawn at random. The earlier SDMA-off run finished all 11 exercises the SDMA-on second attempt never reached (5 passed); qwen-27b passed 2 of those 11.
- **No repeatability estimate.** The rerun of the SDMA-off configuration scored 35 against 41 for the earlier run on the 55 exercises the earlier run finished (9 passed only in the earlier run, 3 only in the rerun). That is two runs, not a variance estimate, and the rerun also had a GPU performance-level change (setup table), so it is not strictly the same configuration; but it shows a gap of six passes between two SDMA-off runs, as large as the 6 to 10 pass gaps between models, so run-to-run noise may be as large as the effect.
- **Seconds per exercise** include server stalls for SDMA-on and the number of tokens each model emits, so they are not a speed measure.
- **Not randomised.** The first four runs were on 2026-11-09 in the order SDMA-on first attempt, SDMA-on second attempt, qwen-27b, SDMA-off earlier run; the rerun followed on 2026-11-10.
- **Counts.** Aider counts were recomputed from per-exercise result files (the `aider-per-exercise.tsv` of each run folder) and agree with the figures in each run's results.jsonl; [artifacts/compare_aider.py](artifacts/compare_aider.py) reproduces the shared sets, tests and language counts from those four files. There is no comparison with a hosted model.

## Sources
Run folders: [flash-sdma-on first attempt](../0007-flash-next-hip-sdma/runs/2026-11-09-first-attempt/) and [second attempt](../0007-flash-next-hip-sdma/runs/2026-11-09-second-attempt/), [flash-sdma-off earlier run](../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/), [flash-sdma-off rerun](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/), [qwen-27b](../0004-qwen-27b-llama-cpp-hip/runs/2026-11-09-arm-a27/); each holds run.md, environment.md and results.jsonl. This entry has no runs of its own. Computation: [artifacts/compare_aider.py](artifacts/compare_aider.py) and its output [artifacts/compare_aider-output.txt](artifacts/compare_aider-output.txt). Commands: [procedure.md](procedure.md). Measurement cells are explained in [method/README.md](../../method/README.md).
