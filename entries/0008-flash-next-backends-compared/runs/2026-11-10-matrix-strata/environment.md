# Environment

Captured: 2026-11-10T17:41:30Z (UTC) by `tools/capture_environment.sh`, after the run: about 12 hours after the server was stopped (05:26:05Z on 2026-11-10; this arm has no sampler log). The capture is a single snapshot of the guest taken once for all four configurations, not at run time. Items whose run-time values are recorded in the run artifacts are listed under "Recorded at run time"; the remaining items are assumed unchanged since the run and are unverified.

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

- Kernel: no first-line or kernel-message file was recorded for this arm.
- Engine: Strata HIP engine, version 0.1.59.1 (artifacts/engine-log-head.txt, line 54: "session is up (engine 0.1.59.1)"); source commit not recorded.
- Engine settings as run: `--mmap-experts --ple-io ram --kv int8 --max-context 49152 --expert-cache auto --prefill 512 --spec 4`, layer split auto across GPUs 0 and 1, `--batch 4` in two groups of two slots, `STRATA_HIP_ADAPT_KERNEL_COPY=1` (artifacts/config-as-run.json; engine log lines 1 and 23, which are lines 2 and 24 of artifacts/engine-log-head.txt).
- Embedding table: the engine log states "PLE table loaded (not locked) (--ple-io ram)" and that the process may lock only 5.8 GiB (RLIMIT_MEMLOCK) (artifacts/engine-log-head.txt).
- Model files: the same four GGUF shards as the llama.cpp configurations, read in place; their sizes and hashes were not recorded by this arm (the llama.cpp arms record 10946618, 49946027488, 4869325888 and 28800138432 bytes; this arm's launcher recorded no invariants file).
- Host memory at launch: MemAvailable 43399516 kB (`artifacts/meminfo-at-launch.txt`).
- Clock state: the GPU performance level of both cards was switched from `auto` to `manual` before the matrix, at about 2026-11-09 19:41Z, the modification time of the two records (`artifacts/clock-pin.txt`: `power_dpm_force_performance_level` `auto` before, `manual` after). The sclk and mclk tables listed are identical before and after, and which level was selected during the runs is not recorded; whether clocks were pinned during measurement is unverified.

## Build commits

```
Strata engine version 0.1.59.1; source commit not recorded by the run.
The Strata launcher recorded no invariants file, binary hash or source state.
```
