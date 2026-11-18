# Environment

Captured at run time by the harness script `env_capture.sh` (not by `tools/capture_environment.sh`) at 2026-11-17T23:35:34Z UTC, just before this run launched its server. The items below come from that capture and from the run's own files; anything not listed was not captured at run time. No later capture is used here.

## Hardware

- Guest memory at capture: MemTotal 48736140 kB, MemAvailable 41298696 kB, Cached 37234972 kB; uptime line `23:35:34 up 9 days,  3:14,  9 users,  load average: 0.73, 0.99, 0.90`.
- CPU model, hypervisor and host configuration (pinning, GPU passthrough method) were not captured at run time; the hardware profile ([v620x2-vm](../../../../hardware/v620x2-vm.md)) lists the after-the-fact captures of 2026-11-10 and says so.

## GPUs

- Two V620 cards at PCI 0000:01:00.0 (card0) and 0000:02:00.0 (card1) (`env_capture.txt`). Memory in use before launch, read from sysfs (label mb) in PCI order: 16 16; socket power from the publisher (W): 14 17.
- GPU performance level `power_dpm_force_performance_level`, "left as found, NOT changed by this night's scripts" (the harness's own words): card0 (0000:01:00.0) `auto`, active sclk line `0: 500Mhz *`; card1 (0000:02:00.0) `auto`, active sclk line `0: 500Mhz *`.

## Kernel

- `Linux 6.8.0-149-generic #149-Ubuntu SMP PREEMPT_DYNAMIC Fri Oct 23 13:21:10 UTC 2026 x86_64`.

## Drivers and runtimes

- The amdgpu module version, the Mesa version and the HIP or ROCm runtime version of the guest were not captured at run time.
- Docker `Docker version 29.1.3, build 29.1.3-0ubuntu3~24.04.2` (`env_capture.txt`).
- Image `vllm-rdna:v0.31.0-extras` (registry path in `artifacts/docker_cmd.txt`), digest `sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127`, image size 13755524252 bytes, created 2026-10-11T16:08:53+02:00 (`docker image inspect`, read before start). Labels: ROCm 7.14.0, PyTorch 2.12.0+rocm7.14.0, Triton 3.7.1, Python 3.12, primary architecture gfx1030, version `v0.31.0-extras-rocm7.14.0`.
- Inside the container at 2026-11-17T23:37:35Z (after the server was healthy): `pip` reports vllm 0.31.0+rdna.rocm714, installed editable from the container's source tree; `_version.py` has `commit_id` None (`artifacts/image_build_identity.txt`); the image labels read at run time give vllm.commit fbe84e9411abcd229bd836deffe23f92176b978e, vllm.ref `rdna_extras`, variant `extras-fork` (`artifacts/env_capture.txt`), so the commit is the label's claim, not verified against the installed tree.
- Model: Qwen3.8-27B GPTQ 4-bit, six safetensors files of 3516829256, 4256318608, 4289980688, 4292011064, 3780319696 and 849400424 bytes plus tokenizer and configuration files; not hashed (`env_capture.txt`).
- Server environment from `artifacts/docker_cmd.txt`: HIP_VISIBLE_DEVICES=0,1, ROCR_VISIBLE_DEVICES=0,1, HSA_OVERRIDE_GFX_VERSION=10.3.0, HSA_ENABLE_SDMA=0, HSA_FORCE_FINE_GRAIN_PCIE=1, VLLM_RDNA_AR=0, VLLM_USE_RDNA2_FA=1, VLLM_RDNA_FORCE_FP16=1, LD_PRELOAD of the container's `libamd_smi`.

## Hypervisor

Not captured at run time.

## Build commits

vLLM commit fbe84e9411abcd229bd836deffe23f92176b978e from the image label (see above); image digest `sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127`.
