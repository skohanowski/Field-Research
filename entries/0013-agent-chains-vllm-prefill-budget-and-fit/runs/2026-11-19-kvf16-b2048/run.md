---
status: unverified
---

# kvf16-b2048

Run status is `unverified`: the harness status was `failed` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 05:11:07 UTC.

## Purpose

Does the llama.cpp control launch of entry 0012 load with an f16 KV cache instead of q8_0? One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- Differs from the control in `-ctk f16 -ctv f16` only.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start: failed.** The model buffer (15.68 GiB) and the f16 KV buffer (12.00 GiB) were allocated, then `cudaMalloc` failed for the 2.34 GiB recurrent-state buffer (`artifacts/server.log` lines 185 to 196); the server exited during load. The device reported 29.96 GiB free at start.
- **warmup:** not run (the server died during load).
- **single12k_cold:** not run (the server died during load).
- **single12k_warm:** not run (the server died during load).
- **x4_warm:** not run (the server died during load).
- **interference_2x40k:** not run (the server died during load).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
