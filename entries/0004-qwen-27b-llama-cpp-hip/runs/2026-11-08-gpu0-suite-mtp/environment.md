# Environment

No environment capture was made at the time of this run (`tools/capture_environment.sh` was not run). The sections below hold only what the run's own records state; every other item is unknown, and a capture of the machine as it is now is not a record of this run. The machine, build and model are those of run `2026-11-07-single-stream-mtp`, whose `environment.md`, `artifacts/device-lines.txt` and `artifacts/build-log-excerpt.txt` hold the device and toolchain facts that were recorded.

## Hardware

- Host CPU model, vCPU count, total memory and NUMA layout: not captured.
- Server threads: 8 for generation and for batch (`-t 8 -tb 8`).
- Available memory reported by the guard and by the cool-down wrapper: 43 GiB before launch and after the suite, 31 to 41 GiB at the starts of the cells (`artifacts/B/guard_*.txt`, `artifacts/B/suite.log`).

## GPUs

The server uses the card at bus address 0000:01:00.0 only (the other card than in the earlier runs), by restricting the visible devices to the card's runtime identifier (`artifacts/B/server_env.txt`, identifier replaced). GPU memory in use after load: 27297 MB, 16 MB on the other card (`artifacts/B/vram_after_load.txt`). Temperatures of this card during the cells are in `artifacts/B/gpu0temps_S*.log`. The amd-smi throttle state was sampled only while the card was idle (four snapshots, `artifacts/B/thermal.log`). Performance level and clock pinning: not recorded.

## Kernel

Kernel release, boot parameters and amdgpu module version: not captured. No kernel log was saved for this run; the original report states earlier SVM mapping failures and two workqueue notices at server start (`artifacts/source-report-excerpts.txt`, `REPORT.md:63-65`).

## Drivers and runtimes

ROCm runtime and HIP library versions, and the Python version of the benchmark client: not captured. Build toolchain: see run `2026-11-07-single-stream-mtp`, `artifacts/build-log-excerpt.txt`.

## Hypervisor

Not captured.

## Build commits

```
llama.cpp HIP build: source commit 70cf1e718b0e10576a474d03779f989635f30975 (upstream 186eab1cb plus one local patch commit), clean working tree at launch, server version string b12162-70cf1e718.
Binary sha256 1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf (artifacts/B/invariants.txt).
Model file Qwen3.8-27B-UD-Q4_K_XL.gguf: hash not recorded in this run (recorded in run 2026-11-08-interference-and-78k).
Projector mmproj-F16.gguf: size and hash not recorded.
```

## Recorded at run time

- Launch invariants (15 of 15 pass): pinned binary, git head and clean tree, patch commit present, command-line flags as intended (`spec=draft-mtp nmax=3 ub=1024 c=196608 np=3`), visible-device variables set, `/props` slot count and context, one ROCm device in the log, `n_slots = 3` and `n_ctx_slot = 196608`, MTP draft context created, GPU memory on the selected card only, corpus checksum, publisher ok (`artifacts/B/invariants.txt`).
- Launch template: the flag line was read at run time from a stored launcher script whose SHA-256 is `087918d0d7e40dc017dc7f799fa512eb61808fc8c43412f4a370cba2cbd15047`; the line is in `artifacts/B/template_src_line5.txt`. The script itself is not in the folder.
- Cool-down and guard margins before the cells: see `run.md`.
