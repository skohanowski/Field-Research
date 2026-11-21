# Environment

Captured at run time by the harness script `env_capture.sh` (not by `tools/capture_environment.sh`) at 2026-11-21T06:13:30Z, just before this run launched its server. The items below come from that capture and from the run's own files (`artifacts/env_capture.txt`, `artifacts/docker_cmd.txt`); anything not listed was not captured at run time. No later capture was made for this run.

## Hardware

- Guest memory at capture: MemTotal 46.48 GiB, MemAvailable 42.04 GiB, Cached 36.32 GiB (kB of /proc/meminfo divided by 1024 squared); uptime line `06:13:30 up 12 days,  9:52,  8 users,  load average: 1.35, 1.87, 1.56`.
- CPU model, hypervisor and host configuration (pinning, GPU passthrough method) were not captured at run time; the hardware profile ([v620x2-vm](../../../../hardware/v620x2-vm.md)) lists the after-the-fact captures and says so.

## GPUs

- Two V620 cards at PCI 0000:01:00.0 and 0000:02:00.0. GPU performance level `power_dpm_force_performance_level`, "left as found, NOT changed by this night's scripts" (the harness's own words): 0000:01:00.0 `auto`, 0000:02:00.0 `auto`. The run used card 0000:02:00.0 only (`ROCR_VISIBLE_DEVICES=1`, `HIP_VISIBLE_DEVICES=0`).
- GPU memory in use before launch, read from sysfs (`mem_info_vram_used`, the harness labels it mb and this repository reads it as MiB), PCI order: 0.02 and 0.02 GiB; GTT in use 0.01 and 0.01 GiB. Total per card 30704 MiB (29.98 GiB; `artifacts/start.out`).

## Kernel

- `Linux 6.8.0-149-generic #149-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:21:10 UTC 2026 x86_64`.

## Drivers and runtimes

- The amdgpu module version, the Mesa version and the HIP or ROCm runtime version of the guest were not captured at run time.
- Docker version 29.1.3, build 29.1.3-0ubuntu3~24.04.2
- Container image `docker.io/blivioniag/vllm-rdna:v0.31.0-extras`, digest `sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127`, created 2026-10-11T16:08:53.999357736+02:00, size 13755524252 bytes (`artifacts/env_capture.txt`, `artifacts/image_digest.txt`). The engine line of `artifacts/server.log` names `v0.31.0+rdna`. The torch, ROCm and Triton versions inside the image were not recorded by this capture.
- Model: Qwen3.8-27B GPTQ 4-bit, six safetensors files, 20984859736 bytes in total by the listing in `artifacts/env_capture.txt`; not hashed.
- Core dumps: core-file size limit 0 (not enabled by the harness).

## Hypervisor

Not captured at run time.

## Build commits

vLLM commit not recorded in this capture (engine line: `v0.31.0+rdna`); image digest as above.
