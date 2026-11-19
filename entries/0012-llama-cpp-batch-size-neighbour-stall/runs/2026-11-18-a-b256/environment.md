# Environment

Captured at run time by the harness script `env_capture.sh` (not by `tools/capture_environment.sh`) at 2026-11-18T23:36:35Z, just before this run launched its server. The items below come from that capture and from the run's own files (`artifacts/env_capture.txt`, `artifacts/cmdline.txt`); anything not listed was not captured at run time. No later capture was made for this run.

## Hardware

- Guest memory at capture: MemTotal 46.48 GiB, MemAvailable 36.78 GiB, Cached 33.07 GiB (MemTotal, MemAvailable and Cached of /proc/meminfo, kB divided by 1024 squared); uptime line `23:36:35 up 10 days, 3:15, 9 users, load average: 0.76, 0.97, 0.94`.
- CPU model, hypervisor and host configuration (pinning, GPU passthrough method) were not captured at run time; the hardware profile ([v620x2-vm](../../../../hardware/v620x2-vm.md)) lists the after-the-fact captures and says so.

## GPUs

- Two V620 cards at PCI 0000:01:00.0 and 0000:02:00.0. GPU performance level `power_dpm_force_performance_level`, "left as found, NOT changed by this night's scripts" (the harness's own words): 0000:01:00.0 `auto`, 0000:02:00.0 `auto`.
- GPU memory in use before launch, read from sysfs (`mem_info_vram_used`, the harness labels it mb and this repository reads it as MiB), PCI order: 0.02 and 0.02 GiB; GTT in use 0.01 and 0.01 GiB.

## Kernel

- `Linux 6.8.0-149-generic #149-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:21:10 UTC 2026 x86_64`.

## Drivers and runtimes

- The amdgpu module version, the Mesa version and the HIP or ROCm runtime version of the guest were not captured at run time.
- llama.cpp server binary `$LLAMA_HIP_SRC/build/bin/llama-server`, sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`; source commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191), 0 dirty entries (`artifacts/env_capture.txt`).
- Environment variables of the server as recorded in `artifacts/invariants.txt`: `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=1`.
- Model: one file of 17559178144 bytes, modified 2026-11-06 22:48:46 (+0000); not re-hashed (`artifacts/invariants.txt`).
- Core dumps: core-file size limit 0 (not enabled by the harness).

## Hypervisor

Not captured at run time.

## Build commits

llama.cpp commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191), clean working tree at launch.
