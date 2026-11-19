---
status: unverified
---

# vllm-tp1-len49152-nomtp

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 04:56:06 UTC.

## Purpose

Diagnostic: the failed `vllm-tp1-ctx49152` launch without the MTP head (no `--speculative-config`). One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- Differs from `vllm-tp1-ctx49152` (entry 0012) in the removal of `--speculative-config` only.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 100 s; `Model loading took 19.02 GiB`, available KV cache 4.8 GiB, GPU KV cache 71,234 tokens; consumed memory (weights and non-torch) 19.62 GiB, peak activation 3.16 GiB, CUDA graph 0.38 GiB (`artifacts/server.log`).
- **single12k_cold (3 requests, seeds 0,1,2):** first token 28.09 s (28.00 to 28.09); decode 17.40 t/s (17.38 to 17.40); prompt 11402 to 11406 tokens by the server's usage count.
- **GPU memory:** highest sysfs reading 27.32 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 9 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
