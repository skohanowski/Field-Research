# Environment

Captured at run time by the harness script `env_capture.sh` (not by `tools/capture_environment.sh`) at 2026-11-17T23:50:35Z UTC, just before this run launched its server. The items below come from that capture and from the run's own files; anything not listed was not captured at run time. No later capture is used here.

## Hardware

- Guest memory at capture: MemTotal 48736140 kB, MemAvailable 44076268 kB, Cached 35696004 kB; uptime line `23:50:35 up 9 days,  3:29,  9 users,  load average: 0.05, 2.14, 2.58`.
- CPU model, hypervisor and host configuration (pinning, GPU passthrough method) were not captured at run time; the hardware profile ([v620x2-vm](../../../../hardware/v620x2-vm.md)) lists the after-the-fact captures of 2026-11-10 and says so.

## GPUs

- Two V620 cards at PCI 0000:01:00.0 (card0) and 0000:02:00.0 (card1) (`env_capture.txt`). Memory in use before launch, read from sysfs (label mb) in PCI order: 16 16; socket power from the publisher (W): 6 7.
- GPU performance level `power_dpm_force_performance_level`, "left as found, NOT changed by this night's scripts" (the harness's own words): card0 (0000:01:00.0) `auto`, active sclk line `S: 0Mhz *`; card1 (0000:02:00.0) `auto`, active sclk line `S: 0Mhz *`.

## Kernel

- `Linux 6.8.0-149-generic #149-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:21:10 UTC 2026 x86_64`.

## Drivers and runtimes

- The amdgpu module version, the Mesa version and the HIP or ROCm runtime version of the guest were not captured at run time.
- llama.cpp server binary `$LLAMA_HIP_SRC/build/bin/llama-server`, sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`; source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, 0 dirty entries; build options GGML_HIP:BOOL=ON GGML_VULKAN:BOOL=OFF (`env_capture.txt`). Server build string `b12191-6ef57cca0` for the llama.cpp 27B runs (`invariants.txt`, `/props`).
- Environment variables of the server as recorded in `invariants.txt`: `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0`.
- Model: one file of 17559178144 bytes, modified 2026-11-06 22:48:46.179594052 (+0000); not re-hashed (`invariants.txt`).
- Core dumps: core pattern `$CORE_DIR/core.%e.%p.%t`, core-file size limit 0 (not enabled by the harness).

## Hypervisor

Not captured at run time.

## Build commits

llama.cpp commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191), clean working tree at launch.
