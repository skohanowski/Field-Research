# Environment

No environment capture was made with this run. The statements below are taken from files written at run time (the boot log, the device probes of 03:37 to 03:44Z, the thermal snapshots, the image digest). The state of the machine at the time of writing is not substituted for the state at run time. Items marked "not captured" are unknown.

## Hardware

- **CPU:** AMD Ryzen Threadripper PRO 3945WX (container `rocminfo`). The vCPU count, memory size, NUMA layout and CPU pinning are not captured.
- **Peer access:** `hipDeviceCanAccessPeer` returned 0 in both directions and `hipDeviceEnablePeerAccess` returned 101 (`artifacts/peer-probe.txt`).
- **Container environment variables:** listed in `artifacts/start_vllm.sh`, including `HSA_ENABLE_SDMA=0`, `HSA_FORCE_FINE_GRAIN_PCIE=1`, `HSA_OVERRIDE_GFX_VERSION=10.3.0` and a `LD_PRELOAD` of the system `libamd_smi`. They are the values in the as-run script text; `/proc/<pid>/environ` was not read. The device-probe container listed the same `HSA_*` values plus `HIP_FORCE_DEV_KERNARG=1` and `HSA_NO_SCRATCH_RECLAIM=1` (probe output not copied); whether they came from the image or from arguments of the probe call is not recorded, so those two may also have been set in the serving container.

## GPUs

- Two AMD Radeon Pro V620, architecture gfx1030, 30704 MB of VRAM each (`artifacts/thermal-snapshots.txt`; marketing name and architecture from the container `rocminfo`, not copied here). Thermal limits read from the publisher: critical 100 C (edge, junction) and 98 C (memory).
- Idle before launch attempt 4: 8 to 10 W and 16 MB VRAM per GPU, edge 23 to 25 C, junction 28 C (`artifacts/thermal-snapshots.txt`, `pre_V1_boot4`). After boot, 27675 MB per GPU (`artifacts/vram-after-boot.txt`).
- The performance level and clock state during the cells are not captured.

## Kernel

Not captured. The only kernel-log file saved was taken at 03:39Z (before the measurements) and is not copied; the host kernel version is not recorded in the run files.

## Drivers and runtimes

- **Kernel driver:** amdgpu 7.1.9.31600000 (container probe at 03:37Z). amd-smi tool 27.1.0, library 27.1.0, reported ROCm version 10.1.0 (`artifacts/amd-smi-version.txt`).
- **Container userspace:** torch 2.12.0+rocm7.14.0 (HIP 7.14.60850), ROCm 7.14 core libraries under `/opt/rocm/core-7.14`; a second, pip-bundled `libamd_smi` is loaded by torch (`artifacts/amdsmi-order.txt`).
- **Attention and kernels:** `RDNA_ATTN` backend, `RDNA2W4A16LinearKernel` for the GPTQ layers, all-reduce through PyNCCL because `VLLM_RDNA_AR=0` (`artifacts/boot-excerpt.txt`).
- **Model:** Qwen3.8-27B GPTQ 4-bit, mounted read-only at `/model`; the server resolved the architectures `Qwen3_5ForConditionalGeneration` and, for drafting, `Qwen3_5MTP` (`artifacts/boot-excerpt.txt`). Maximum model length 131072. The model's file hashes and the identity of the quantiser are not captured.
- The docker version and the host distribution are not captured.

## Hypervisor

Not captured. Whether the machine ran as a virtual guest at the time of the run, and how the GPUs were attached, is not recorded in these files.

## Build commits

- **vLLM:** version 0.31.0+rdna, V1 engine, from the container image `docker.io/blivioniag/vllm-rdna:v0.31.0-extras`, digest `sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127` (`artifacts/image-digest.txt`). The source commit inside the image is not captured, and `build_commit` is therefore absent from `results.jsonl`.
