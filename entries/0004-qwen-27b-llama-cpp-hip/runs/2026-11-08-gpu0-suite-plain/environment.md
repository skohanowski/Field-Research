# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files at run time. Anything not listed was not recorded; no value is taken from the machine as it is now. The invariant record of this run was overwritten and is transcript-grade only (see `run.md`).

## Hardware

- Two AMD Radeon Pro V620 cards (PCI addresses 01:00.0 and 02:00.0, per the pre-run listing of the 2026-11-07-single-stream-plain run). This run used the card at 01:00.0 (GPU0): VRAM rose on that card only, from 16 MB to 27779 MB after load, with 16 MB on the other card (`artifacts/invariants-transcript.txt`, `artifacts/timestamps.txt`).
- CPU model, host memory size and how the cards are attached were not recorded. The server used 8 threads (`-t 8 -tb 8`, `artifacts/cmdline.txt`; `n_threads = 8`, `artifacts/server.log`). Available memory read 32 to 43 GiB at the guard calls (`artifacts/suite.log`, `artifacts/guard.txt`).

## GPUs

- Architecture gfx1030 and 30704 MiB per card are taken from the 2026-11-07-single-stream-plain llama-bench device line; they are not printed in this run's files.
- Thermal guard margins: 66 C before launch and at the first cell, then 36, 34 and 28 C at the start of the second to fourth cells, and 50 C after the stop (`artifacts/suite.log`, `artifacts/guard.txt`). The margin shrank over the suite.
- `artifacts/thermal.log` holds five snapshots: two after load (02:56:28 and 02:56:43, 30 C junction on GPU0), one at the suite end (03:13:44, 47 C), one after the stop (03:14:05, 40 C) and one after the following server loaded (03:14:36, 37 C, labelled as this suite but taken after it ended). All GPU0 throttle readings are UNTHROTTLED. The per-second temperature logs of the suite are not copied, so temperature during the cells is not available here.

## Kernel

Kernel release and version: not recorded.

## Drivers and runtimes

- amdgpu driver version, HIP runtime version and ROCm release: not recorded.
- The server log reports `n_ctx_seq (294912) > n_ctx_train (262144)` and "Flash Attention over K/V rows not supported, set to disabled" for the layer-3 fused-operation check (`artifacts/server.log:20-22,30`); the server was started with `--flash-attn on`.
- The server log has no micro-batch line, and no `-b` or `-ub` flag was passed.
- Server environment: `ROCR_VISIBLE_DEVICES` and `HIP_VISIBLE_DEVICES` both set to the card's device id (`artifacts/server-env.txt`, restored from the transcript of the live-server reading).

## Hypervisor

Not recorded.

## Build commits

```
llama.cpp (upstream checkout plus one local commit):
  HEAD 70cf1e718b0e10576a474d03779f989635f30975 (patch commit present, working tree clean at launch)
  server build_info b12162-70cf1e718
  llama-server sha256 1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf
Model: Qwen3.8-27B-UD-Q4_K_XL.gguf and mmproj-F16.gguf; file hashes not recorded in this run's files
  (a model sha256 appears in the 2026-11-08-78k run, taken about 1.5 hours earlier).
Source launcher: sha256 0ba378fe3d60c80d6bccf3a302b83269075aa96645e17832cb18e15719761032 (artifacts/launcher-template.txt).
```

Source: `artifacts/invariants-transcript.txt`, `artifacts/launcher-template.txt`. The binary hash equals those of the first two runs.
