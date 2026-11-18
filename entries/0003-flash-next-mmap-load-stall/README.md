---
title: Flash-Next with full GPU offload stalls on mmap load; load mode none or dio was healthy after a reboot
date: 2026-11-07
outcome: partial
hardware: v620x2-vm
tags: [qwen3.8-flash-next, iq3_xxs, q3_k_xl, llama.cpp, hip, mmap, load-mode, dio, page-cache, stall]
summary: With every layer on the two GPUs and the default mmap load, 3 of 3 Flash-Next starts were not healthy when stopped (two after 20 min and about 30 min, one at 10.6 min by a harness rule), while --load-mode none and dio, started after a guest reboot with no default-mode control, were healthy in 57.7 s and 35.4 s and decoded 21.1 and 21.3 t/s on a 12k prompt; the flag is not separated from the reboot and the cause is not established.
formerly: [E0002, E0011, E0010]
---

## Takeaway
When serving Flash-Next UD-IQ3_XXS with llama.cpp HIP, all layers on the two GPUs and a model larger than host memory (46.5 GiB), `--load-mode none` or `dio` was healthy where the default mmap load was not; this was seen on one build with one start per mode, and no full-offload Q3_K_XL start was made with either flag (two four-slot Q3_K_XL starts with `--load-mode none` and `--n-cpu-moe 6` or `8`, in a different setup, ran out of GPU memory; see [0002](../0002-flash-next-cpu-moe-offload/)). With the default mmap load, 3 of 3 starts never reported healthy: `/health` stayed at 503 after waits of 10.6 min, 20 min and about 30 min (the first by a stop rule, the last stopped at 30 min), while the process ran at 100 % CPU. With `none` and `dio`, 2 of 2 starts were healthy in 57.7 s (cold page cache) and 35.4 s (warm page cache), and a 12k-token prompt then decoded at 21.1 and 21.3 t/s. The cause of the stall is not established. The load-mode starts ran after a guest reboot (uptime 437 s and 1344 s at launch, against 29534 s at the 04:42 stalled start), so a fresh boot, not the flag, may explain why they were healthy.
Confidence: one operator, one session per configuration, every figure unverified; no run-time environment capture; the two load-mode starts had different page-cache states and no default-mode start was made in their session or after the reboot that preceded them, so the flag is not separated from the fresh boot.

## Setup
| label | engine, build | model and quant | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| mmap-default | llama.cpp HIP, f7591a6a0 (b12190, full hash f7591a6a01f9273de03331732bdc0b39721168be) | Flash-Next UD-IQ3_XXS (77.87 GiB, 4 shards); one start also with UD-Q3_K_XL (89.46 GB, 4 shards) | no `--load-mode` flag (server prints `load_mode = mmap`) | 2 | not recorded for the stalled starts, which ran in the boot before 2026-11-08 20:21; the later boot shows Linux 6.8.0-149 (log line truncated) and amdgpu 3.65.0 (a 2026-11-09 log); HIP and ROCm versions unknown; KVM guest per a 2026-11-10 snapshot | no capture at run time, see [environment.md](runs/2026-11-08-cold-12k-load-none/environment.md) and [hardware/v620x2-vm.md](../../hardware/v620x2-vm.md) |
| load-none | same | UD-IQ3_XXS | `--load-mode none` | 2 | the later boot above | same |
| load-dio | same | UD-IQ3_XXS | `--load-mode dio` | 2 | the later boot above | [environment.md](runs/2026-11-08-cold-12k-load-dio/environment.md) |

Common flags: `-ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on -c 32768 -np 1 -ctk q8_0 -ctv q8_0 -fa on`, one slot of 32768 tokens, SDMA at its default (variable not set; the server environment was not captured). The host presents 46.5 GiB of memory to the server; the server log puts 25.13 GiB and 25.43 GiB of the model on the two cards and a 26.82 GiB per-layer embedding table in a memory-mapped CPU buffer, so the model does not fit in host memory. Commands: [procedure.md](procedure.md).

## Results
| config | scenario | figures | status | source |
|---|---|---|---|---|
| mmap-default, IQ3_XXS | start 04:42 UTC, 20 min deadline | `/health` 503 at 1202.4 s; 560.6 GB on the whole-disk read counter (6.7 times the 83.63 GB of shards); 8487 kernel SVM-failure lines | failed: not healthy in 20 min, stopped | artifacts/iq3-xxs-default-load-starts.txt |
| mmap-default, IQ3_XXS | earlier start, 01:37 UTC | `/health` 503 at 10 min 36 s; 355.9 GB on the disk counter | aborted: stopped by a harness rule on SVM-line count, not a measured deadline | artifacts/iq3-xxs-default-load-starts.txt |
| mmap-default, Q3_K_XL | start with `--fit on`, 21:51 UTC | `/health` 503 for about 30 min; process read 118.99 GB (1.33 times the 89.46 GB of shards) at 25.4 min; fit step aborted at 1.07 s because `-ngl 99` was set | failed: never healthy, stopped | artifacts/q3-k-xl-start-1-and-2.txt |
| load-none | single12k_cold, 3 seeds, cold page cache (0.75 GiB at launch) | healthy at 57.7 s; 54.87 GB read; decode 21.06 t/s (21.00 to 21.13); first token 9.24 s (9.22 to 11.43); prefill 1308.8 t/s | worked | runs/2026-11-08-cold-12k-load-none/results.jsonl (single12k_cold) |
| load-dio | single12k_cold, 3 seeds, warm page cache (41.9 GiB at launch) | healthy at 35.4 s; 54.83 GB read; decode 21.34 t/s (21.13 to 21.40); first token 9.27 s (9.23 to 9.34); prefill 1306.5 t/s | worked | runs/2026-11-08-cold-12k-load-dio/results.jsonl (single12k_cold) |
| mmap-default plus `--n-cpu-moe 4`, IQ3_XXS | two starts | first: stopped at 142 s by the SVM rule; second: healthy at 802.5 s, 286.5 GB read | aborted (first), worked (second) | artifacts/iq3-xxs-default-load-starts.txt |
| mmap-default plus `--n-cpu-moe 8`, IQ3_XXS | one start | healthy at 215 s; 114.9 GB read | worked | artifacts/iq3-xxs-default-load-starts.txt |
| mmap-default plus `--n-cpu-moe 8`, Q3_K_XL | one start | healthy at 11 min 27 s | worked | artifacts/q3-k-xl-start-1-and-2.txt |

Decode, first-token and prefill figures are medians of three requests of about 12,066 prompt tokens, one slot, no cache reuse, all stopped by the model at 508 to 539 tokens. Disk figures are decimal GB from the whole-disk counter of the machine, which also counts other readers; the stalled start's own process counter read 107.58 GB (1.29 times the shards) at the same time, so the whole-disk figure is not the amount read by the server. Experts-on-CPU measurements are in [0002](../0002-flash-next-cpu-moe-offload/); four-stream behaviour of the `none` configuration is in [0007](../0007-flash-next-hip-sdma/).

## What went wrong
**Symptom.** With all 49 layers offloaded and the default load, the server log stops 54 s after launch, after the buffer-size lines. `/health` keeps returning 503 (`Loading model`). The main process stays in state R at 100 % CPU (16 min 51 s of CPU time at 20 min) and VRAM stays at about 25.4 and 25.7 GiB from 123 s on. File-backed resident memory equals the page cache (43.0 against 43.1 GiB) and does not move; available memory never fell below 42.8 GiB; no out-of-memory kill and no GPU ring, reset or lost-device line appeared.

**Kernel messages.** `amdgpu: SVM mapping failed, exceeds resident system memory limit` was logged 8487 times in the 20 min start, 4758 times in the `--n-cpu-moe 4` start that became healthy, 867 times in the `--n-cpu-moe 8` IQ3_XXS start that became healthy, and 0 times in both load-mode starts. The message does not separate healthy from unhealthy starts.

**What differs under `none` and `dio`.** The placement is the same except for one 0.49 GiB buffer: `CPU_Mapped` under the default load, `ROCm_Host` under `none` and `dio` (497.31 MiB; artifacts/iq3-xxs-default-load-starts.txt, artifacts/iq3-xxs-load-mode-starts.txt). Whether that bears on the stall was not examined. Both load-mode starts still map the four shards read-only, because `--lazy-mode on` needs mmap (recorded in a run report from the process memory map; the listing was not saved).

**Tried.** Experts on the CPU (`--n-cpu-moe 4` and `8`) loaded under mmap, in 802.5 s and 215 s; the first `--n-cpu-moe 4` start was stopped at 142 s by a rule that killed servers on SVM-line count, and the same flags later became healthy, so that stop was premature. The two load-mode starts were healthy in under a minute and are the workaround.

**Resolution.** Unresolved as to cause. Workaround established by observation only: `--load-mode none` or `dio`.

**Not run.** For both load-mode runs only the single-stream cold 12k cell was run. Warm single-stream, four-stream, aider and OpenCode cells were not run; the reason is not recorded (the `none` server had one slot, so no four-stream cell was possible on it). The default mode was not repeated after the load-mode starts, so there is no control start in their session; the guest was rebooted between the last default-mode start (05:04 UTC) and the load-mode starts (20:28 and 20:43 UTC on 2026-11-08). The load-mode run with `none` showed no decode stall in its three single requests; a stall under four concurrent cold streams is described in [0007](../0007-flash-next-hip-sdma/).

## How we know
- The 20 min start: `/health` poll log ends "did not become healthy in 20 min" at 1202.4 s; process state, per-30 s monitor rows and SVM counts are in artifacts/iq3-xxs-default-load-starts.txt. Two separate IQ3_XXS starts without `--n-cpu-moe` behaved the same way (the earlier one ended at a stop rule); a Q3_K_XL start also stalled, in one session.
- Load-mode starts: health times, buffer lines, kernel-log filters (SVM and other lines both empty) and disk counters are in artifacts/iq3-xxs-load-mode-starts.txt and in each run's artifacts/ (health_poll.log, server.log, meminfo_*.txt).
- Hypothesis, unverified: the default load of 83.63 GB through a page cache of about 43 GiB re-reads pages repeatedly. For it: file-backed memory equals the cache size and is flat, the whole-disk counter reaches 6.7 times the model size, the process spins with VRAM static. Against or unexamined: no refault, eviction or fault counters were taken; the per-process counter shows only 1.29 times; `none` and `dio` still map the shards; the kernel's resident-memory limit named in the SVM message was not recorded.
- Limits. The load times come from health polls every 10 s, one session each, so 35.4 s against 57.7 s does not compare `dio` with `none`: the `dio` start found the page cache warm (41.9 GiB, left by the `none` start) and the `none` start found it cold. With `dio` the cache grew by 0.79 GiB while about 51 GiB was read from disk, consistent with direct I/O bypassing the cache (inferred; no cache counters). Decode figures differ by 1.3 % between the two runs; seed 2 produced 530 and 517 tokens at temperature 0 in the two runs, and the cause was not examined. The first request of the `none` run was slower (prefill 1058.9 t/s, first token 11.43 s) while the lazily read table was still being loaded. Kernel, driver, ROCm and hypervisor versions were not captured at run time; model files were not hashed; the benchmark client and monitor scripts are not published; the as-run Q3_K_XL stalled command line was not saved and is reconstructed from a run report. A kernel-log dump taken after the Q3_K_XL `--n-cpu-moe 8` start holds 3276 SVM lines inside that start's load window, though the run report says none appeared there; the first SVM line of the first Q3_K_XL start is not known. The run reports for both load-mode runs are in the run folders.

## Sources
- runs/2026-11-08-cold-12k-load-none/ and runs/2026-11-08-cold-12k-load-dio/: run.md, environment.md, results.jsonl and artifacts/.
- artifacts/iq3-xxs-default-load-starts.txt, artifacts/iq3-xxs-load-mode-starts.txt, artifacts/q3-k-xl-start-1-and-2.txt, artifacts/launch-commands.txt.
- Commands to reproduce: [procedure.md](procedure.md).
