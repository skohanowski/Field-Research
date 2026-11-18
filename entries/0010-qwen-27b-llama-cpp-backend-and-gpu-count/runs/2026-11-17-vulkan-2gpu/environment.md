# Environment

Captured at run time by the harness script `env_capture.sh` (not by `tools/capture_environment.sh`) at 2026-11-17T22:35:48Z UTC, just before this run launched its server. The items below come from that capture and from the run's own files; anything not listed was not captured at run time. No later capture is used here.

## Hardware

- Guest memory at capture: MemTotal 48736140 kB, MemAvailable 43155932 kB, Cached 39797836 kB; uptime line `22:35:48 up 9 days,  2:14,  9 users,  load average: 0.40, 0.37, 0.30`.
- CPU model, hypervisor and host configuration (pinning, GPU passthrough method) were not captured at run time; the hardware profile ([v620x2-vm](../../../../hardware/v620x2-vm.md)) lists the after-the-fact captures of 2026-11-10 and says so.

## GPUs

- Two V620 cards at PCI 0000:01:00.0 (card0) and 0000:02:00.0 (card1) (`env_capture.txt`). Memory in use before launch, read from sysfs (label mb) in PCI order: 16 16; socket power from the publisher (W): 14 17.
- GPU performance level `power_dpm_force_performance_level`, "left as found, NOT changed by this night's scripts" (the harness's own words): card0 (0000:01:00.0) `auto`, active sclk line `S: 0Mhz *`; card1 (0000:02:00.0) `auto`, active sclk line `S: 0Mhz *`.
- Vulkan devices at capture: index 0 bus 1 and index 1 bus 2 are `AMD Radeon Pro V620 (RADV NAVI21)`, index 2 is `llvmpipe` (CPU renderer) (`env_capture.txt`, `vk_devices.txt`).

## Kernel

- `Linux 6.8.0-149-generic #149-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:21:10 UTC 2026 x86_64`.

## Drivers and runtimes

- The amdgpu module version, the Mesa version and the HIP or ROCm runtime version of the guest were not captured at run time.
- llama.cpp server binary `$LLAMA_VK_SRC/build/bin/llama-server`, sha256 `8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e`; source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, 0 dirty entries; build options GGML_HIP:BOOL=OFF GGML_VULKAN:BOOL=ON (`env_capture.txt`). Server build string `b12191-6ef57cca0` for the llama.cpp 27B runs (`invariants.txt`, `/props`).
- Environment variables of the server as recorded in `invariants.txt`: `LD_LIBRARY_PATH=$LLAMA_VK_SRC/build/bin GGML_VK_VISIBLE_DEVICES=0,1`.
- Model: one file of 17559178144 bytes, modified 2026-11-06 22:48:46.179594052 (+0000); not re-hashed (`invariants.txt`).
- Core dumps: core pattern `$CORE_DIR/core.%e.%p.%t`, core-file size limit 0 (not enabled by the harness).

## Hypervisor

Not captured at run time.

## Build commits

llama.cpp commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191), clean working tree at launch.
