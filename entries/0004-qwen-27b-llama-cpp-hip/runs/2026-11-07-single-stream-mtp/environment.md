# Environment

No environment capture was made at the time of this run (`tools/capture_environment.sh` was not run). The sections below hold only what the run's own records state; every other item is unknown, and a capture of the machine as it is now is not a record of this run.

## Hardware

- Host CPU model, vCPU count, total memory and NUMA layout: not captured.
- Server threads: 8 for generation and for batch (`-t 8 -tb 8`, `artifacts/B_mtp_n3/cmdline.txt`).
- Available memory reported by the guard before each launch: 43 GiB (`guard mem=43G`, `artifacts/B_mtp_n3/guard_before.txt`); 39 to 43 GiB at the guard calls of the cells (`guard_runs.txt`, `guard_after.txt`).

## GPUs

Two AMD Radeon Pro V620 cards, gfx1030, 30704 MiB each, PCIe maximum capability Gen 4 x16 (`MAX_PCIE_WIDTH 16`, `MAX_PCIE_SPEED 16 GT/s`; the negotiated link was not recorded), at bus addresses 0000:01:00.0 and 0000:02:00.0; ROCm lists two gfx1030 agents (`artifacts/device-lines.txt`). The servers of this run use the card at 0000:02:00.0 only, by restricting the visible devices; the server log shows one ROCm device. GPU memory in use after load: 25553 MB (cell B) and 26103 MB (cell C), 16 MB on the other card (`artifacts/*/invariants.txt`). Performance level and clock pinning during the run: not recorded.

## Kernel

Kernel release, boot parameters and amdgpu module version: not captured. The kernel log held 3276 `amdgpu: SVM mapping failed, exceeds resident system memory limit` lines stamped 22:27:04 to 22:33:25 on 2026-11-07, before the run started and inside the load window of the start in entry 0002's run 2026-11-07-cold-12k (`artifacts/kernel-log-precheck.txt`).

## Drivers and runtimes

- ROCm runtime and HIP library versions: not captured. The run's original report refers to the stack as "ROCm 10.1" (`artifacts/source-report-excerpts.txt`, `REPORT.md:14-15`).
- Build toolchain recorded in the build log: GNU C and C++ 13.3.0, HIP compiler Clang 24.0.0, OpenSSL 3.0.13, Release build with a native-architecture CPU backend (`artifacts/build-log-excerpt.txt`).
- Python for the benchmark client: not recorded.

## Hypervisor

Not captured. Whether the machine is a virtual machine, and its hypervisor, are not stated in this run's records.

## Build commits

```
llama.cpp HIP build: source commit 70cf1e718b0e10576a474d03779f989635f30975 (upstream 186eab1cb plus one local patch commit), clean working tree at launch, server version string b12162-70cf1e718.
Binary sha256 1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf (artifacts/build-and-model.txt).
Model file Qwen3.8-27B-UD-Q4_K_XL.gguf, 17559178144 bytes; hash not recorded in this run (recorded in run 2026-11-08-interference-and-78k).
Projector mmproj-F16.gguf: size and hash not recorded.
```

## Recorded at run time

- Launch invariants (13 of 13 pass in both servers): pinned binary as the process image, git head and clean tree, patch commit present, binary newer than the commit, command-line flags as intended, `/props` slot count and context, one ROCm device in the log, GPU memory on the selected card only, corpus checksum, thermal publisher ok (`artifacts/*/invariants.txt`).
- Thermal state: publisher and hwmon temperatures and amd-smi throttle state before and after each client call (`artifacts/*/thermal.log`).
- Disk and network activity of other work on the machine during the run: not logged; the original report mentions a concurrent model download (`artifacts/source-report-excerpts.txt`, `REPORT.md:46-47`).
