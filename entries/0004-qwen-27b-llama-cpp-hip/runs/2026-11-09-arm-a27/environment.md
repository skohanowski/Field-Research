# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files at run time. Anything not listed was not recorded for this run. The guest's later environment snapshots belong to other runs and are not evidence about this one; their values are not copied here.

## Hardware

- CPU as reported by the server log: AMD Ryzen Threadripper PRO 3945WX 12-Cores, 16 hardware threads visible, 8 used for generation and for batch processing (`-t 8 -tb 8`); 47593 MiB of host memory reported by the server (`artifacts/server-log-excerpts.txt:6,7`).
- Available memory at launch: 45266020 kB (`artifacts/launch-records.txt`).
- Host memory size of the machine, host-side configuration (pinning, how the GPUs are passed through) and whether the machine is a virtual guest were not recorded for this run.

## GPUs

- Two AMD Radeon Pro V620 cards are present (PCI addresses 01:00.0 and 02:00.0 in the run's thermal records). The server was restricted to one with `HIP_VISIBLE_DEVICES=1`; the server log names it `ROCm0 : AMD Radeon Pro V620 (30704 MiB, 30676 MiB free)` at PCI address 0000:02:00.0 (`artifacts/server-log-excerpts.txt:5`; the address is in the original log line 77, not excerpted).
- Memory on the used card: model buffer 16053.22 MiB, KV cache 6528.00 MiB (target) and 768.00 MiB (MTP draft context), recurrent-state buffer 2394.00 MiB, compute buffers 1064.04 MiB (target) and 292.03 MiB (draft) (`artifacts/server-log-excerpts.txt:163,185,190,197,220,229`). Used memory read 27659 MB at the last sampler reading (`artifacts/health-thermal.txt`). The first card read 16 MB throughout.
- Architecture gfx1030 is not stated in this run's files; it is known for the same cards from other runs' captures and is unverified here.

## Kernel

- Kernel log first line recorded at the end of the run: `Linux version 6.8.0-149-g` (truncated by the recorder), consistent with a 6.8.0-149 generic kernel (`artifacts/health-thermal.txt`).
- No kernel messages other than routine ones were recorded since launch (the run's file is empty).

## Drivers and runtimes

- HIP runtime version, ROCm release and amdgpu driver version: not recorded for this run. The server log shows `ROCm : NO_VMM = 1` and flash-attention quantisation support `q4_0-q4_0,q8_0-q8_0,f16-f16,bf16-bf16` (`artifacts/server-log-excerpts.txt:7`).
- Environment of the server: `HIP_VISIBLE_DEVICES=1`. `HSA_ENABLE_SDMA` is not set by the run's launcher, and the quality report describes this arm as running with SDMA at its default. The process environment was recorded for `HIP_VISIBLE_DEVICES` only, so a value inherited from the launching shell is not excluded by the run's files.
- Server build string `b12191-6ef57cca0` (`artifacts/invariants.txt`); compiled with GNU 13.3.0 for Linux x86_64 (server log header line 3, not excerpted).
- Benchmark harness: aider commit `5dc9490` (the `commit_hash` field of the 59 result files); the container image is not recorded.

## Hypervisor

Not captured for this run.

## Build commits

```
llama.cpp HIP build: source commit 6ef57cca0890d25e883a918bfc047ce42743434f (clean working tree at launch, dirty_entries=0), server build_info b12191-6ef57cca0.
Binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3.
Model: Qwen3.8-27B UD-Q4_K_XL, one file of 17559178144 bytes (file modified 2026-11-06 22:48:46 UTC); not hashed.
```

Source: `artifacts/invariants.txt:2-3,5-6,8`. The server's /props reports `model_ftype` "Q4_K - Medium", four slots of 49152 tokens, sampling defaults top-k 20 and top-p 0.95 (matching the sampling metadata of the model file, which also holds temperature 1.0; the run sets `--temp 0`), and no vision, video or audio modality (props record and server log lines 17-19, not copied).
