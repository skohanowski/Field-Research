# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files at run time. Anything not listed was not recorded; no value is taken from the machine as it is now.

## Hardware

- Two AMD Radeon Pro V620 cards (PCI addresses 01:00.0 and 02:00.0, per the pre-run listing of the 2026-11-07-single-stream-plain run). This run used the card at 02:00.0 (GPU1): VRAM rose on that card only, from 16 MB to 20006 MB after load (`artifacts/invariants.txt`).
- CPU model, host memory size and how the cards are attached were not recorded. The server used 8 threads (`-t 8 -tb 8`, `artifacts/cmdline.txt`). Available memory read 38 to 43 GiB at the guard calls (`artifacts/guard.txt`).

## GPUs

- Architecture gfx1030, 30704 MiB per card (from the 2026-11-07-single-stream-plain llama-bench device line; not printed in this run's files).
- Thermal guard margins: 64, 62, 46, 42 and 48 C (`artifacts/guard.txt`).
- GPU1 reported THROTTLED in 40 of 48 monitor snapshots, at 240 to 251 W socket power; the other 8 snapshots (idle and ramp) read UNTHROTTLED (`artifacts/thermal.log`).

## Kernel

Kernel release and version: not recorded.

## Drivers and runtimes

- amdgpu driver version, HIP runtime version and ROCm release: not recorded.
- The server log reports "Flash Attention over K/V rows not supported, set to disabled" for the layer-3 fused-operation check (`artifacts/server.log`); the server was started with `--flash-attn on`.
- The server log has no KV-size or micro-batch line; the context is evidenced by `n_ctx_slot = 98304` and `kv_unified = 'true'` (`artifacts/invariants.txt`), and the batch sizes are not recorded (no `-b` or `-ub` flag was passed, so the server defaults applied).
- Server environment: `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES` set by the launching wrapper to the card's device id (read from the wrapper, which is outside the run folder; the process environment was not captured).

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
Model: Qwen3.8-27B-UD-Q4_K_XL.gguf, sha256 3f227079003add2511437e5b1e94812e363385225bf6a9b47b0054a72bc8b01e
Multimodal projector: mmproj-F16.gguf, hash not recorded.
```

Source: `artifacts/binary-and-model.txt`, `artifacts/invariants.txt`. The binary and build are the same as in the 2026-11-07-single-stream-plain run (equal hash).
