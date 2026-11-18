# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files at run time or at the crash (server log, launch invariants, kernel log tail). Anything not listed here was not recorded for this run. The sibling run [entry 0008's `2026-11-10-matrix-hip-sdma-off` environment file](../../../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/environment.md) is a snapshot of what is stated to be the same guest, taken about 27 hours after this run ended (2026-11-10 17:41Z against the last log reading of 2026-11-09 14:54Z); it is not evidence about this run's state and its values are not copied here.

## Hardware

- The server log's system line reports 16 hardware threads with 8 used for generation and for batch processing (`-t 8 -tb 8`, `artifacts/cmdline.txt`). The server log is not copied into this folder.
- Available memory at launch: 45225316 kB (`artifacts/launch-records.txt`).
- CPU model, host memory size and host-side configuration (pinning, how the GPUs are passed through) were not recorded for this run.

## GPUs

- Two AMD Radeon Pro V620, 30704 MiB each, at PCI addresses 01:00.0 and 02:00.0 (server log: ROCm0 and ROCm1, 30530 MiB free each after initialisation). Architecture gfx1030 is taken from the sibling run's capture and is unverified for this run.
- Model buffers: 25734.67 MiB on the first card, 26044.00 MiB on the second, plus 497.31 MiB of host buffer (`artifacts/server-log-load-lines.txt`).

## Kernel

- Kernel log first line recorded after the crash: `Linux version 6.8.0-149-g` (truncated by the recorder), consistent with a 6.8.0-149 generic kernel.
- The kernel log tail holds three workqueue notices from the amdgpu userptr restore worker (8:17, 11:53 and 12:38 UTC on 2026-11-09, before this run's launch) and then the segfault line of the crash (`artifacts/crash-evidence.txt`). The tail was captured after the crash.
- The kernel log shows the amdgpu drivers initialised on 2026-11-08 at 20:21 UTC, so the guest had not rebooted between that time and the crash, unless the log was rotated (not checked).

## Drivers and runtimes

- amdgpu DRM driver 3.65.0 (kernel log). Driver package version: not recorded.
- HIP runtime: `libamdhip64.so.7.16.26385`, named by the crash line (`artifacts/crash-evidence.txt:8`). ROCm release: not recorded.
- Environment of the server: `HSA_ENABLE_SDMA=0`, `HIP_VISIBLE_DEVICES=0,1` (`artifacts/sdma_env.txt:1` for `HSA_ENABLE_SDMA=0`; `artifacts/invariants.txt:10` for `HIP_VISIBLE_DEVICES`; the prefix in `artifacts/cmdline.txt` is assembled from these two files).
- Server build string `b12191-6ef57cca0` (`artifacts/invariants.txt`).
- Benchmark harness: aider commit `5dc9490` (the same commit as the rerun's result files record); the container image is not recorded.

## Hypervisor

Not captured for this run. The sibling run's snapshot reports a KVM guest; that the earlier run used the same guest is stated by the quality report and not independently checked.

## Build commits

```
llama.cpp HIP build: source commit 6ef57cca0890d25e883a918bfc047ce42743434f (clean working tree at launch, dirty_entries=0), server build_info b12191-6ef57cca0.
Binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3.
Model: Qwen3.8-Flash-Next UD-IQ3_XXS, four shards of 10946618, 49946027488, 4869325888 and 28800138432 bytes; not hashed.
```

Source: `artifacts/invariants.txt:2-3,5-9,11`. The commit, binary hash and shard sizes equal those recorded for the rerun.
