# Environment

No environment capture was made for this run; `tools/capture_environment.sh` did not exist at the time. This file lists what the run's own files record. Nothing here is taken from the machine's present state. Items not recorded are marked as such.

## Hardware

- Guest memory: 46 GiB total, 43 GiB available, no swap, before the first start (`artifacts/model-files.txt`, `free -g`). The exact MemTotal was not recorded.
- CPU model and vCPU count: not recorded. The server was run with 8 threads (`-t 8 -tb 8`, `artifacts/cmdline.txt`). The same machine is described in [method/README.md](../../../../method/README.md) as a 16-vCPU Ryzen Threadripper PRO 3945WX guest; that description is not a capture of this run.
- Storage: the model and the root filesystem are on one ext4 volume on a QEMU virtual disk (400G, 33G available), not a guest-visible NVMe device (`artifacts/model-files.txt`).
- Kernel parameters recorded: `vm.swappiness=60`, `vm.overcommit_memory=0`.

## GPUs

- Two GPUs at PCI addresses 0000:01:00.0 and 0000:02:00.0 (`artifacts/sampler.log:5`), selected with `HIP_VISIBLE_DEVICES=0,1`.
- Model and architecture: not recorded by any tool in the run's files. The run's report calls them two V620 cards; per-card memory of 30704 MB is stated there and not in a retained file. Peak used VRAM during the benchmark was 22808 MB and 28984 MB (`artifacts/sampler.log`).
- Clock state, power limits and the host side of the passthrough: not recorded.

## Kernel

Not recorded. The kernel-log dumps in the run (`artifacts/dmesg-excerpts.txt`) are timestamped with the dump command's wall-clock conversion and carry no kernel version.

## Drivers and runtimes

- amdgpu driver, ROCm and HIP runtime versions: not recorded.
- Compiler of the llama.cpp build: GNU 13.3.0 (`llama-server --version`, `artifacts/model-files.txt`).
- Model: Qwen3.8-Flash-Next, quantisation UD-Q3_K_XL (`/props` `model_ftype` "Q3_K - Medium"), four shards of 10946618, 49742117248, 10911746208 and 28800138432 bytes, 89464948506 bytes in total (`artifacts/model-files.txt`, `artifacts/props.json`). Hashes were not computed.

## Hypervisor

The virtual disk and optical drive are named QEMU devices (`artifacts/model-files.txt`), which indicates a QEMU guest. The hypervisor version and the GPU passthrough method are not recorded.

## Build commits

```
llama.cpp (HIP build): source commit f7591a6a01f9273de03331732bdc0b39721168be
llama-server --version: 0.9.0-dev (build 12190, commit f7591a6a0); /props build_info b12190-f7591a6a0
```

The state of the working tree and the binary hash were not recorded. The build is the checkout the operator used for exploratory runs, not a pinned build (run report). The two starts of 2026-11-09 mentioned in the entry README used a different source commit and are not part of this run.
