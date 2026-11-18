# Environment

Captured: 2026-11-10T17:41:30Z (UTC) by `tools/capture_environment.sh`, after the run: about 18 hours after the last sampler reading of this arm (23:43:46Z on 2026-11-09). The capture is a single snapshot of the guest taken once for all four configurations, not at run time. Items whose run-time values are recorded in the run artifacts are listed under "Recorded at run time"; the remaining items are assumed unchanged since the run and are unverified.

## Hardware

The guest sees a 16-vCPU Threadripper PRO 3945WX and 46.5 GiB of memory (MemTotal 48736140 kB, no swap). Host-side configuration (CPU pinning, how the two GPUs are passed through, host kernel) is not captured.

```
Architecture:                            x86_64
CPU(s):                                  16
Model name:                              AMD Ryzen Threadripper PRO 3945WX 12-Cores
Thread(s) per core:                      1
Core(s) per socket:                      16
Socket(s):                               1
L3 cache:                                256 MiB (16 instances)
NUMA node(s):                            1
MemTotal:       48736140 kB
SwapTotal:             0 kB
```

## GPUs

```
01:00.0 Display controller [0380]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 21 [Radeon Pro V620] [1002:73a1]
02:00.0 Display controller [0380]: Advanced Micro Devices, Inc. [AMD/ATI] Navi 21 [Radeon Pro V620] [1002:73a1]
Marketing Name:          AMD Radeon Pro V620                
Name:                    gfx1030                            
apiVersion         = 1.4.318
deviceType         = PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
deviceName         = AMD Radeon Pro V620 (RADV NAVI21)
driverName         = radv
driverInfo         = Mesa 25.2.8-0ubuntu0.24.04.4
apiVersion         = 1.4.318
deviceType         = PHYSICAL_DEVICE_TYPE_DISCRETE_GPU
deviceName         = AMD Radeon Pro V620 (RADV NAVI21)
driverName         = radv
driverInfo         = Mesa 25.2.8-0ubuntu0.24.04.4
apiVersion         = 1.4.318
deviceType         = PHYSICAL_DEVICE_TYPE_CPU
deviceName         = llvmpipe (LLVM 20.1.2, 256 bits)
driverName         = llvmpipe
driverInfo         = Mesa 25.2.8-0ubuntu0.24.04.4 (LLVM 20.1.2)
```

## Kernel

```
Linux 6.8.0-149-generic
x86_64
PRETTY_NAME=Ubuntu 24.04.5 LTS
cmdline:  ro console=tty1 console=ttyS0 crashkernel=512M
```

## Drivers and runtimes

```
amdgpu module: 7.1.9.31600000
amdgpu modinfo version: 7.1.9.31600000
ROCm: 10.1.0
Vulkan Instance Version: 1.3.275
libdrm-amdgpu1 2.4.125-1ubuntu0.1~24.04.2
mesa-vulkan-drivers 25.2.8-0ubuntu0.24.04.4
Python 3.12.3
```

## Hypervisor

```
systemd-detect-virt: kvm
Hypervisor vendor:                       KVM
Virtualization type:                     full
```

## Recorded at run time

- Kernel: the first kernel-log line recorded for the arm reads `Linux version 6.8.0-149-g...` (truncated by the recorder; `artifacts/dmesg-first-line.txt`), consistent with the captured 6.8.0-149-generic. Routine kernel messages since launch are two workqueue warnings at uptimes 91221 s and 95861 s (artifacts/health-thermal.txt).
- GPU memory: 30704 MiB per card (server log lines 5 and 6: ROCm0 and ROCm1, `artifacts/server-log-device-lines.txt`).
- Model: Qwen3.8-Flash-Next, quantisation UD-IQ3_XXS, four GGUF shards of 10946618, 49946027488, 4869325888 and 28800138432 bytes (artifacts/invariants.txt, lines 5 to 8). Hashes were not computed (`model_sha256=not re-hashed`).
- llama.cpp server: version string `b12191-6ef57cca0`, binary sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`, source commit below, `dirty_entries=0` (artifacts/invariants.txt, lines 2, 3 and 14).
- Environment of the server process: `HSA_ENABLE_SDMA=0`, `HIP_VISIBLE_DEVICES=0,1`; core-file limit unlimited and a core pattern pointing into a directory of the work area were recorded at launch (artifacts/invariants.txt, lines 10 to 13).
- Host memory at launch: MemAvailable 44465436 kB (`artifacts/meminfo-at-launch.txt`); the embedding table (27465 MiB per the comment in the original launcher) was read into host RAM, with a resident set of 31458552 kB at the last sampler line.
- Clock state: the GPU performance level of both cards was switched from `auto` to `manual` before the matrix, at about 2026-11-09 19:41Z, the modification time of the two records (`artifacts/clock-pin.txt`: `power_dpm_force_performance_level` `auto` before, `manual` after). The sclk and mclk tables listed are identical before and after, and which level was selected during the runs is not recorded; whether clocks were pinned during measurement is unverified.
- HIP runtime: the library version used by this run was not recorded. The crash line of the earlier reference run on the same machine names `libamdhip64.so.7.16.26385` (`../../../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/artifacts/crash-evidence.txt:8`), which is the only library version stated in the sources read.

## Build commits

```
llama.cpp HIP build: source commit 6ef57cca0890d25e883a918bfc047ce42743434f (clean working tree at launch), server build_info b12191-6ef57cca0.
Binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3.
```
