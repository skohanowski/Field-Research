# Environment

Captured: 2026-12-07T02:41:28Z (UTC)

## Hardware

```
Architecture:                            x86_64
CPU(s):                                  16
Model name:                              AMD Ryzen Threadripper PRO 3945WX 12-Cores
Thread(s) per core:                      1
Core(s) per socket:                      16
Socket(s):                               1
L3 cache:                                256 MiB (16 instances)
NUMA node(s):                            1
MemTotal:       48736120 kB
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
Linux 6.8.0-151-generic
x86_64
PRETTY_NAME=Ubuntu 24.04.5 LTS
cmdline:  ro console=tty1 console=ttyS0 amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000 crashkernel=512M
```

## Drivers and runtimes

```
amdgpu module: 7.1.9.31600000
amdgpu modinfo version: 7.1.9.31600000
ROCm: unavailable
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

## Build commits

```
no repositories listed in BUILD_REPOS
arm H2 local-flash-next-iq3-hip ubatch 1024; captured at run time just after the launch (2026-12-07T02:41:28Z)
```

## Notes added at publication

Captured at run time (2026-12-07T02:41:28Z), after the server was healthy and before the end-of-run steps; it is a copy of the capture file with local paths, host name and addresses replaced by placeholders.
The line `ROCm: unavailable` is what the capture tool printed. This arm's server ran the HIP backend (its log lists ROCm0 and ROCm1), so the HIP runtime version of this run is not recorded.
