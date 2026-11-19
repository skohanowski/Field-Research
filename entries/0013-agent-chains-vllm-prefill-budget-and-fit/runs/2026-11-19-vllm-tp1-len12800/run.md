---
status: unverified
---

# vllm-tp1-len12800

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 04:26:05 UTC.

## Purpose

Diagnostic for the one-GPU fit failure: the failed `vllm-tp1` launch with `--max-model-len 12800`. One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- The command line differs from `vllm-tp1` in `--max-model-len` only.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 115 s; `Model loading took 20.98 GiB`, available KV cache 2.04 GiB, GPU KV cache 17,828 tokens; consumed memory (weights and non-torch) 21.85 GiB, peak activation 3.7 GiB, CUDA graph 0.47 GiB (`artifacts/server.log`).
- **single12k_cold (3 requests, seeds 0,1,2):** first token 28.70 s (28.63 to 28.74); decode 29.08 t/s (28.71 to 29.75); prompt 11402 to 11406 tokens by the server's usage count.
- **GPU memory:** highest sysfs reading 26.8 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 9 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
