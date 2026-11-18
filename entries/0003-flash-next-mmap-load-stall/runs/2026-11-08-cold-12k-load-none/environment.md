# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are what the run's own files and the two later runs on the same guest record. Anything not listed was not recorded.

## Hardware

- The server log reports an AMD Ryzen Threadripper PRO 3945WX (12 cores) with 47593 MiB of host memory, 16 hardware threads, of which 8 are used for generation and for batch processing (`artifacts/server-log-excerpt.txt:5-6`).
- Available memory at launch: 45578472 kB; page cache 789032 kB, which is a cold cache (`artifacts/load-and-memory.txt`, meminfo_at_launch block).
- The guest had booted about 7 minutes before the launch: the process listing of the first attempt (`../../../0007-flash-next-hip-sdma/runs/2026-11-09-first-attempt/artifacts/stall-evidence.txt`, threads.txt block) shows the guest up for 8 h 50 min at 05:11:56 on the next day, i.e. booted near 20:21 on 2026-11-08.
- Host-side configuration (CPU model of the host, pinning, how the GPUs are passed through, host memory) was not recorded.

## GPUs

- Two AMD Radeon Pro V620, 30704 MiB each, at PCI addresses 01:00.0 and 02:00.0 (`artifacts/server.log:111-112`; `artifacts/server-log-excerpt.txt:3-4`).
- Architecture gfx1030 is not in this run's files; the reproducer log of the same guest on the next day prints `arch=gfx1030` for both devices (`../../../0007-flash-next-hip-sdma/runs/2026-11-09-stall-isolation-sdma-on/artifacts/sdma-repro/A1-repro.log:4-5`).
- Model buffers: 25734.67 MiB on the first card, 26044.00 MiB on the second, 497.31 MiB of host buffer, 27465.95 MiB mapped for the embedding table (`artifacts/server-log-excerpt.txt:14-17`).

## Kernel

- The kernel log's first line is truncated by the recorder at `Linux version 6.8.0-149-g` (`artifacts/load-and-memory.txt`), consistent with a 6.8.0-149 generic kernel. The kernel log had 1263 lines when read after the benches.

## Drivers and runtimes

- amdgpu DRM driver 3.65.0 (boot-time line, `../../../0007-flash-next-hip-sdma/runs/2026-11-09-first-attempt/artifacts/kernel-log-excerpt.txt`, same boot). The driver package version is not recorded.
- HIP and ROCm runtime versions are not recorded for this run. A snapshot of the guest taken on 2026-11-10 (the environment file of entry 0008 ([environment.md](../../../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/environment.md))) lists ROCm 10.1.0; it postdates this run by two days and is not taken as this run's state.
- The log's system line reports `ROCm : NO_VMM = 1` and flash-attention quantised-KV support (`artifacts/server.log:9`).
- Environment of the server: `HIP_VISIBLE_DEVICES=0,1` and `LD_LIBRARY_PATH` set by the launcher text (`artifacts/start_server.sh`); no `HSA_ENABLE_SDMA`. No process environment was captured.
- Benchmark client: a Python client (`bench_conc.py`), not included, issuing requests against the local server.

## Hypervisor

Not captured for this run. The 2026-11-10 snapshot in entry 0008's environment file reports a KVM guest; that this run used the same guest rests on the shared machine and boot time, not on a capture.

## Build commits

```
llama.cpp HIP build: build 12190 (f7591a6a0), compiled with GNU 13.3.0 (artifacts/server-log-excerpt.txt:2).
Source tree path: the "current" checkout of the machine (not a commit-pinned tree); full commit hash, working-tree state and binary hash not recorded.
Model: Qwen3.8-Flash-Next UD-IQ3_XXS, four shards; sizes recorded only by the later runs' launch records (10946618, 49946027488, 4869325888 and 28800138432 bytes); not hashed.
```
