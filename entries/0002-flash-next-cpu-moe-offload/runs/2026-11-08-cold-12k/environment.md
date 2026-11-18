# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run, and none is substituted. The items below are the fragments recorded in the run's own files at run time. Anything not listed was not recorded.

## Hardware

- CPU as reported by the server log: AMD Ryzen Threadripper PRO 3945WX, "12-Cores", 47593 MiB of memory visible; 16 hardware threads, of which 8 are used for generation and batch processing (`-t 8 -tb 8`) (`artifacts/server.log:7-8`).
- Memory at launch (kernel meminfo, KiB values converted): MemFree 0.81 GiB, MemAvailable 43.29 GiB, Cached 42.87 GiB. The cache held model data left by the preceding server (`artifacts/report-excerpt.txt:30`).
- Storage: the model was read from a block device the monitor calls `sda`; device model and type were not recorded. Read volume is in `artifacts/monitor.log` (`sda_read_B_since_launch`).
- Host-side configuration (core pinning, memory ballooning, how the GPUs are attached) was not recorded.

## GPUs

- Two AMD Radeon Pro V620, 30704 MiB each, PCI addresses 0000:01:00.0 (ROCm0) and 0000:02:00.0 (ROCm1); 30530 MiB free each when the model devices were selected (`artifacts/server.log:5-6,110-111`).
- Architecture (gfx1030) is not stated in this run's files.
- Model buffers: 21884.66 MiB on ROCm0, 26044.00 MiB on ROCm1, host buffers of 27465.95 MiB (embedding table, lazily read), 3850.00 MiB and 497.31 MiB (`artifacts/server.log:193-197`). VRAM in use after load: 23625 MB and 27111 MB (`artifacts/invariants.txt:10`).

## Kernel

- Kernel version: not recorded.
- Kernel-log content since launch: 4758 `SVM mapping failed` lines, seven "already allocated by SVM" lines and one `svm_range_restore_work` workqueue warning; no amdgpu ring, reset or lost message (`artifacts/svm-timestamps.txt`, `artifacts/kernel-log-other.txt`, `artifacts/report-excerpt.txt:55`). The kernel log ring had wrapped, so the first lines of the load are not in the final dump; the counts come from a monitor that appended new lines every 30 s.

## Drivers and runtimes

- HIP/ROCm version, amdgpu driver version and KFD limits: not recorded. The server log states `ROCm : NO_VMM = 1` and was compiled with GNU 13.3.0 on Linux x86_64 (`artifacts/server.log:2,8`).
- Environment of the server process: the launcher exports `LD_LIBRARY_PATH` (build directory) and `HIP_VISIBLE_DEVICES=0,1` and does not set `HSA_ENABLE_SDMA` (`artifacts/launch.sh`). The process environment was not captured (`/proc/<pid>/environ` was not read), so the SDMA state rests on the launcher text. The default is SDMA enabled.
- Load mode: `load_mode = mmap` with lazy reading of the embedding table (`artifacts/server.log:186-187`).

## Hypervisor

Not captured for this run. [method/README.md](../../../../method/README.md) describes the machine as a KVM guest; that this run used the same guest is not recorded in the run's files.

## Build commits

```
llama.cpp HIP build: source commit f7591a6a01f9273de03331732bdc0b39721168be (checked at launch, artifacts/invariants.txt:3); server build 12190, commit f7591a6a0, version 0.9.0-dev (artifacts/invariants.txt:4).
Model: Qwen3.8-Flash-Next UD-IQ3_XXS, four GGUF shards, 77.87 GiB (3.78 bits per weight), 176.94 B parameters (artifacts/server.log:109,164); not hashed.
Binary hash: not recorded.
```
