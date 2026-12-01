# Environment

Not captured at run time by `tools/capture_environment.sh`. The capture below was made after the run, at
2026-12-01T15:33:18Z, on the same boot as the run: boot 2 of entry 0018's ECC change, whose boot id (read at capture
time) matches the one in this run's `artifacts/invariants.txt`, written there as `<boot-id-2>`. The same script run on
the same boot before any of this entry's runs, at 2026-11-30T20:01:34Z for entry 0018
(`../../../0018-flash-next-iq3-long-context-ecc-off/runs/2026-11-30-runE1-iq3-c229k-ub512-eccoff/environment.md`),
printed the same kernel, command line, amdgpu, Mesa, libdrm and llama.cpp values. Values read at the run's own launch
are in `artifacts/invariants.txt` (binary sha256, llama.cpp commit, device list with 31.98 GiB (32752 MiB) per device,
server properties); everything else below is assumed, not shown, to match the run.

- Run: R1 (launched 2026-11-30T21:31:32Z).
- Hardware profile: [v620x2-vm](../../../../hardware/v620x2-vm.md); GPUs used: 2 (PCI 01:00.0 and 02:00.0), GPU ECC off.
- Kernel: 6.8.0-151-generic, with `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` on the kernel
  command line (capture below).
- GPU driver: amdgpu module 7.1.9.31600000 (capture below). Runtime: Vulkan, Mesa 25.2.8 RADV; no ROCm runtime in use.
- Hypervisor: KVM, full virtualisation (capture below); the guest's kernel log on this boot names
  `QEMU Standard PC (Q35 + ICH9, 2009)` (entry 0018, `artifacts/ecc-change/boot2/journal_k_boot.txt`); the
  hypervisor version was not recorded.
- Engine: llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (build b12191), from the run's
  `artifacts/invariants.txt`.

Captured: 2026-12-01T15:33:18Z (UTC)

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
llama.cpp: 6ef57cca0890d25e883a918bfc047ce42743434f
```
