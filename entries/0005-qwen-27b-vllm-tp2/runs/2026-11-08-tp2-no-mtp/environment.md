# Environment

No environment capture was made at run time. This file lists what the run's records establish and states what is unknown. Nothing here is taken from the present state of the machine.

## Hardware

- GPUs: two AMD Radeon Pro V620, architecture gfx1030, 72 compute units each, 30704 MB of VRAM each (`artifacts/rocminfo-extract.txt`, listing made in the container earlier in the session; VRAM from `artifacts/thermal-snapshots.txt`).
- CPU model, core count, system memory, whether the machine is a virtual machine, and the host-side GPU configuration: not recorded for this run.
- Peer access between the two GPUs is absent: `hipDeviceCanAccessPeer` returns 0 in both directions and `hipDeviceEnablePeerAccess` returns error 101 (`artifacts/peer-probe.txt`, probe made at 03:44Z in the same session).

## GPUs

- Idle before launch: 37 and 39 C edge, 9 and 10 W, 16 MB VRAM in use (`artifacts/thermal-snapshots.txt:2-3`).
- Highest values in the snapshots around the cells: hotspot 49 C, memory 58 C, power 75 W (`artifacts/thermal-snapshots.txt`). Throttle state was not captured.
- GPU clocks and power caps: not recorded.

## Kernel

Not recorded for this run. The kernel release is unknown.

## Drivers and runtimes

- Host monitoring tool, read in the same session at 03:39Z: AMDSMI tool 27.1.0, library 27.1.0, amdgpu module 7.1.9.31600000, reported ROCm version 10.1.0 (`artifacts/host-amd-smi-version.txt`). Whether these were the values at 04:32Z is not recorded.
- Container image `docker.io/blivioniag/vllm-rdna:v0.31.0-extras`, digest `blivioniag/vllm-rdna@sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127`, resolved at launch (`artifacts/image-digest.txt:5`).
- vLLM 0.31.0+rdna (V1 engine), Python 3.12, NCCL 2.30.4 (`artifacts/boot-excerpt.txt`). The torch and HIP runtime versions inside the image are not recorded. The image carries ROCm userspace 7.14 according to the launcher comment (`artifacts/start_vllm.sh` is a copy; the original comment is in `artifacts/launch-diff-as-run.txt`) and the preloaded library path `/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0`.
- Linear kernel `RDNA2W4A16LinearKernel` (GPTQ), attention backend `RDNA_ATTN`, all-reduce through `PYNCCL` (`artifacts/boot-excerpt.txt`).
- Environment of the container: the saved launch arguments (`artifacts/launch-args-as-run.json`) hold the server arguments only. The container's `-e` settings are in `artifacts/start_vllm.sh`, a parameterised copy of the launcher file used for the run: `LD_PRELOAD` of the system `libamd_smi`, `VLLM_RDNA_AR=0`, `HSA_ENABLE_SDMA=0`, `HSA_FORCE_FINE_GRAIN_PCIE=1`, `HSA_OVERRIDE_GFX_VERSION=10.3.0`, `GPU_MAX_HW_QUEUES=2` and others. A capture of the running container's environment was not made. The launcher differs from the unmodified original launcher in two environment lines (`artifacts/launch-diff-as-run.txt`).

## Hypervisor

Not recorded. Whether the machine was a guest is not stated in this run's records.

## Build commits

- vLLM source commit: not recorded; the version string is `0.31.0+rdna` and the image digest above identifies the build.
- Model: directory `Qwen3.8-27B-GPTQ-4bit` served as `local-qwen-3.8-27b`, architecture `Qwen3_5ForConditionalGeneration`, weights cast from bfloat16 to float16 at load. File hashes, shard sizes, quantisation group size and the source of the checkpoint are not recorded.
