# Environment

No environment capture was made at the time of this run (`tools/capture_environment.sh` was not run). The sections below hold only what the run's own records state; every other item is unknown, and a capture of the machine as it is now is not a record of this run. The machine, build and model are those of run `2026-11-07-single-stream-mtp`, whose `environment.md` and `artifacts/device-lines.txt` and `artifacts/build-log-excerpt.txt` hold the device and toolchain facts that were recorded.

## Hardware

- Host CPU model, vCPU count, total memory and NUMA layout: not captured.
- Server threads: 8 for generation and for batch (`-t 8 -tb 8`).
- Available memory reported by the guard: 37 to 43 GiB at the guard calls of the cells (`artifacts/*/guard_*.txt`).

## GPUs

The servers use the card at bus address 0000:02:00.0 only; the other card (0000:01:00.0) stays idle with 16 MB in use. GPU memory in use after load: 25850 MB in I1 (`artifacts/I1_n2_ub512/invariants.txt`; the other cells' values are in their own `invariants.txt`). The loaded card reads THROTTLED in 167 of 201 amd-smi readings with socket power up to 252 W (`artifacts/*/thermal.log`). Performance level and clock pinning: not recorded.

## Kernel

Kernel release, boot parameters and amdgpu module version: not captured. No kernel log was saved during or after this run.

## Drivers and runtimes

ROCm runtime and HIP library versions, and the Python version of the benchmark client: not captured. Build toolchain: see run `2026-11-07-single-stream-mtp`, `artifacts/build-log-excerpt.txt`.

## Hypervisor

Not captured.

## Build commits

```
llama.cpp HIP build: source commit 70cf1e718b0e10576a474d03779f989635f30975 (upstream 186eab1cb plus one local patch commit), clean working tree at launch, server version string b12162-70cf1e718.
Binary sha256 1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf.
Model file Qwen3.8-27B-UD-Q4_K_XL.gguf sha256 3f227079003add2511437e5b1e94812e363385225bf6a9b47b0054a72bc8b01e (artifacts/build-and-model.txt).
Projector mmproj-F16.gguf: size and hash not recorded.
```

## Recorded at run time

- Launch invariants (13 of 13 pass in each of the five servers), as in run `2026-11-07-single-stream-mtp`, plus `n_slots` and `n_ctx_slot` from the server log (`artifacts/*/invariants.txt`).
- Thermal state: publisher and hwmon temperatures and amd-smi state before and after each client call and every 20 s during it (`artifacts/*/thermal.log`). Junction temperature at most 77 C in the publisher readings and 78 C in one hwmon reading.
- Concurrent activity on the machine: the original report records a download of about 84 GB during the overlap cells; the activity itself is not logged (`artifacts/source-report-excerpts.txt`).
