# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files at run time. Anything not listed was not recorded; no value is taken from the machine as it is now.

## Hardware

- Two AMD Radeon Pro V620 cards at PCI addresses 01:00.0 and 02:00.0, each listed with PCIe Gen4 x16 (maximum capability or negotiated link not stated in the listing; pre-run listing, 22:46:22Z; the listing carries device serial identifiers and is not copied). This run used the card at 02:00.0 (GPU1): VRAM rose on that card only, from 16 MB to 23743 MB after load (`artifacts/invariants.txt`).
- CPU model, host memory size and how the cards are attached were not recorded. The server used 8 threads for generation and batch (`-t 8 -tb 8`, `artifacts/cmdline.txt`; `n_threads = 8`, `artifacts/server.log`). Available memory read 40 to 43 GiB at the guard calls (`artifacts/guard.txt`).

## GPUs

- Architecture gfx1030, 30704 MiB per card (llama-bench device line, `artifacts/llama-bench.txt`: one ROCm device, `VMM: no`, `Wave Size: 32`).
- Thermal guard margins at the calls: 70, 68, 50, 42 and 50 C (`artifacts/guard.txt`). The monitor's GPU1 junction reading was 28 C after load and 57 C at the peak snapshot (`artifacts/thermal.log`).
- The monitor's throttle field read UNTHROTTLED in all 16 per-GPU readings of `artifacts/thermal.log`.

## Kernel

Kernel release and version: not recorded. The kernel log excerpt carries only uptime-based and wall-clock stamps (`artifacts/dmesg-excerpt.txt`).

## Drivers and runtimes

- amdgpu driver version, HIP runtime version and the ROCm release: not recorded. The summary report refers to the ROCm installation as "ROCm 10.1" when explaining why `rocm-smi` was unavailable (`artifacts/report-excerpts.txt`); no file confirms the release.
- llama.cpp HIP backend (`ggml_cuda_init`, one ROCm device found). The server log reports "Flash Attention over K/V rows not supported, set to disabled" for the layer-3 fused-operation check (`artifacts/server.log:20-21`); the server was started with `--flash-attn on`.
- The tensors of block 64, including its `nextn.*` tensors, are reported as unused and ignored (`artifacts/server.log:5-19`); the server ran with `--spec-type none`.
- Server environment: `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES` set by the launching wrapper to the card's device id. This is read from the wrapper, which is outside the run folder; the server's process environment was not captured for this run.

## Hypervisor

Not recorded.

## Build commits

```
llama.cpp (upstream checkout plus one local commit):
  HEAD 70cf1e718b0e10576a474d03779f989635f30975
       "Port local patches: tool-arg any-order parsing and json-schema degradation"
  parent 186eab1cb "ci: fix build-cmake-pkg ccache (#31705)"
  working tree clean at launch; binary newer than HEAD commit
  server build_info b12162-70cf1e718
  llama-server sha256 1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf
Model: Qwen3.8-27B-UD-Q4_K_XL.gguf (16.34 GiB, 27.32 B parameters as printed by llama-bench) and mmproj-F16.gguf.
  File hashes were not recorded in this run's folder; a sha256 of the model file appears in the 2026-11-08-78k run.
```

Source: `artifacts/binary.txt`, `artifacts/invariants.txt`, `artifacts/llama-bench.txt`. The llama-bench binary is identified only by its printed build (`70cf1e718 (12162)`); its hash is not recorded.
