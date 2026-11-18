# Environment

Captured at run time by the harness script `env_capture.sh` (not by `tools/capture_environment.sh`) at 2026-11-18T12:46:40Z UTC, just before this run launched its server. The items below come from that capture and from the run's own files; anything not listed was not captured at run time. No later capture is used here.

## Hardware

- Guest memory at capture: MemTotal 48736140 kB, MemAvailable 42562756 kB, Cached 40027020 kB; uptime line `12:46:40 up 9 days, 16:25,  9 users,  load average: 0.24, 0.39, 0.30`.
- CPU model, hypervisor and host configuration (pinning, GPU passthrough method) were not captured at run time; the hardware profile ([v620x2-vm](../../../../hardware/v620x2-vm.md)) lists the after-the-fact captures of 2026-11-10 and says so. The server log names the CPU as an AMD Ryzen Threadripper PRO 3945WX with 12 cores (`artifacts/server.log` line 7).

## GPUs

- Two V620 cards at PCI 0000:01:00.0 (card0) and 0000:02:00.0 (card1) (`artifacts/env_capture.txt`). Memory in use before launch, read from sysfs in PCI order: 16 16 MiB; socket power from the publisher (W): 14 14.
- Vulkan device order from `vulkaninfo`: index 0 is bus 1, index 1 is bus 2, index 2 is a software renderer (llvmpipe) that the run does not use (`artifacts/vk_devices.txt`); the server log maps Vulkan0 to 0000:01:00.0 and Vulkan1 to 0000:02:00.0.
- GPU performance level `power_dpm_force_performance_level`, "left as found, NOT changed by this night's scripts" (the harness's words): both cards `auto`, active sclk line `S: 0Mhz *`.

## Kernel

- `Linux 6.8.0-149-generic #149-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:21:10 UTC 2026 x86_64`.

## Drivers and runtimes

- The amdgpu module version, the Mesa version and the HIP or ROCm runtime version of the guest were not captured at run time. The server log names the Vulkan driver as RADV (NAVI21).
- llama.cpp server binary `$LLAMA_VK_SRC/build/bin/llama-server`, sha256 `8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e`, build b12191; source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, 0 dirty entries; build options GGML_HIP:BOOL=OFF GGML_VULKAN:BOOL=ON (`artifacts/env_capture.txt`).
- Environment variables of the server as recorded in `artifacts/invariants.txt`: `LD_LIBRARY_PATH=$LLAMA_VK_SRC/build/bin GGML_VK_VISIBLE_DEVICES=0,1`.
- Model: four shards of 10946618, 49946027488, 4869325888 and 28800138432 bytes (83626438426 in total, 77.88 GiB); not re-hashed (`artifacts/invariants.txt`).
- MTP head file `$HEAD_DIR/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf`, 2786204800 bytes (2.59 GiB); the harness recorded the expected sha256 `8087dbb39fc73f79ac069b1debe4069a44b73ada900c8bd761569d43a5a90231` and a verification stamp of 2026-11-18T12:29:15Z written by its download script after hashing, which agrees with the publisher's listed value; the file was not re-hashed at launch (`artifacts/invariants.txt`, `report/download_sidecar.log` under the entry's `artifacts/sidecar-test/`). It is not published (2.79 GB).
- Core dumps: core pattern `$CORE_DIR/core.%e.%p.%t`, core-file size limit 0 (not enabled by the harness).
- The server answered `/props` with 4 slots of 49152 tokens of context each, temperature 0 and build `b12191-6ef57cca0` (`artifacts/invariants.txt`, `props_check=OK`).

## Hypervisor

Not captured at run time.

## Build commits

llama.cpp commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191), clean working tree at launch.
