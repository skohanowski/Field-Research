# Environment

No environment capture was made at run time (`tools/capture_environment.sh` was not run), and none was made afterwards: the present state of the machine is not substituted for the state at run time. This file lists what the run's own files record and what they do not.

## Hardware

Recorded by the server log (`artifacts/S1_cold12k/server-log-excerpt.txt`):

- CPU: AMD Ryzen Threadripper PRO 3945WX 12-Cores; 16 threads available to the server (`n_threads = 8 (n_threads_batch = 8) / 16`); 47593 MiB host memory visible at launch.
- Host memory at launch: about 43 GiB available and about 43 GiB of file pages cached (`artifacts/S*/monitor.log`, first sample).
- Storage: the block device read by the server appears as `sda` in the disk counters (`run_telemetry.log`). Its type and speed are not recorded.

Not recorded: NUMA layout, CPU frequency governor, swap, host-side configuration.

## GPUs

- Two AMD Radeon Pro V620, 30704 MiB each (30676 MiB free at start), listed as ROCm0 and ROCm1 at PCI addresses 0000:01:00.0 and 0000:02:00.0 (`artifacts/S1_cold12k/placement_extract.txt:1-2`, `server-log-excerpt.txt`, the server's device-selection lines).
- Used memory after load, from the vendor tool: GPU 0 19767 MB, GPU 1 27119 MB (server 1); 20309 and 27987 MB (server 2); 22008 and 29622 MB (server 3) (`artifacts/S*/invariants.txt`).
- Idle before launch: 16 MB used, 8 to 10 W (`vram_before.txt`).
- Temperatures: junction 28 C idle after load; hottest junction reading during the cells 48 C (server 1), 65 C (server 2), 63 C (server 3); memory up to 46 C; mean power up to 252 W (`artifacts/S*/analysis.txt`). The guard reported margins of 58.0 to 70.0 C before the launches and seeds.
- GPU architecture name, firmware and clocks: not recorded.

## Kernel

Not recorded. The kernel version, boot parameters and kernel-log excerpts of this run were not saved.

## Drivers and runtimes

Not recorded: amdgpu driver version, ROCm and HIP versions, `HSA_*` variables. The launcher exports `LD_LIBRARY_PATH` (the build's binary directory) and `HIP_VISIBLE_DEVICES=0,1` only (`artifacts/start_server.sh`); the launcher script as run is not stored. The server's process environment was not captured, so the SDMA setting is the runtime default by inference from the launcher text.

## Hypervisor

Not recorded. No hypervisor, CPU-pinning or GPU pass-through details were captured, and the run's files do not state whether the host was virtualised.

## Build commits

- llama.cpp: source commit `f7591a6a01f9273de03331732bdc0b39721168be`, version string `0.9.0-dev (build 12190, commit f7591a6a0)`, GNU 13.3.0, Linux x86_64. The run's invariant check compared the source tree's HEAD with this commit and the running executable's path with the expected build directory; it passed for all three servers (`artifacts/S*/invariants.txt`).
- Model: UD-IQ3_XXS, four shards; file size 77.87 GiB (3.78 bits per weight), 176.94 B parameters (`server-log-excerpt.txt`). SHA-256 of the shards was not recomputed.
- Benchmark client: not stored; prompt SHA-256 values are in each row of `bench.jsonl`; the corpus hash check passed (`corpus_sha.txt`).
