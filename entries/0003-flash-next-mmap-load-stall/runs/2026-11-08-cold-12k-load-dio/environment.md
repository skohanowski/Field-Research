# Environment

No environment capture was made for this run, and none is substituted from the present state of the machine. This file lists what the run's own files record; everything else is unknown. Sibling explorations of the same machine carry snapshots taken on later dates; those are not evidence for 2026-11-08.

## Hardware

Recorded by the server at start (`artifacts/server.log:5-8`):

- Two GPUs, each reported as AMD Radeon Pro V620 with 30704 MiB.
- CPU reported as AMD Ryzen Threadripper PRO 3945WX 12-Cores, 47593 MiB of host memory visible to the server; 8 threads used of 16 available.
- Host memory at launch: MemFree 1929420 kB, MemAvailable 45488308 kB, Cached 43919448 kB (`artifacts/meminfo_at_launch.txt`).
- Not recorded: total memory by `/proc/meminfo`, swap, CPU topology, NUMA layout, host-side CPU pinning and passthrough configuration.

## GPUs

Two Radeon Pro V620 devices; the architecture name (gfx1030), PCI addresses and VBIOS were not recorded in the run files. The thermal log names the two devices by PCI address (`artifacts/thermal.log`). Free VRAM before launch: 30676 MiB per card (`artifacts/server.log:5-6`); used VRAM before launch 16 MB per card (`artifacts/vram_before.txt`). VRAM after the benchmark calls: 27162 and 27615 MB (`artifacts/run_telemetry.log:30`). The GPU performance level and clock state during the run were not recorded.

## Kernel

The first kernel-log line recorded reads `Linux version 6.8.0-149-g` (truncated by the recorder; `artifacts/dmesg_first_line_latest.txt`). The full release string, distribution and kernel command line were not recorded.

## Drivers and runtimes

Not recorded: the amdgpu driver version, the ROCm and HIP runtime versions and the Python version of the client. The server was built with GNU 13.3.0 for Linux x86_64 (`artifacts/server.log:2`). The server's system information line reports `ROCm : NO_VMM = 1` and the flash-attention KV quantisations compiled in (`artifacts/server.log:8`). Process environment: `LD_LIBRARY_PATH` and `HIP_VISIBLE_DEVICES=0,1` are set by the launcher text; no capture of the server process environment exists, so `HSA_ENABLE_SDMA` is inferred to be unset from the launcher text only.

## Hypervisor

Not recorded in the run files. Sibling explorations of this machine describe a KVM guest; that description is not verified for this run.

## Build commits

llama.cpp HIP build: version string `b12190-f7591a6a0`, i.e. build number 12190 at abbreviated commit `f7591a6a0` (`artifacts/server.log:2`). The full commit hash, the working-tree state and the binary hash were not recorded. The model files (four UD-IQ3_XXS shards) were not hashed and their sizes were not recorded in this run.
