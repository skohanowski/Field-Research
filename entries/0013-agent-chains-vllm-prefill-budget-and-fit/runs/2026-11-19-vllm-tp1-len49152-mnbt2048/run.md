---
status: unverified
---

# vllm-tp1-len49152-mnbt2048

Run status is `unverified`: the harness status was `failed` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 04:41:05 UTC.

## Purpose

Diagnostic: the failed `vllm-tp1-ctx49152` launch with `--max-num-batched-tokens 2048`. One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- Differs from `vllm-tp1-ctx49152` (entry 0012) in `--max-num-batched-tokens` only; differs from `vllm-tp1` in two settings.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start: failed (did not fit).** At `--max-model-len 49152` vLLM needed 3.84 GiB of KV cache and had 2.2 GiB; its own estimate of the maximum model length was **24000** tokens (the harness's `status.txt` cut this number short). `Model loading took 20.98 GiB`; the log line `Available KV cache memory` read 2.26 GiB (`artifacts/server.log`).
- **warmup:** not run (the server never became healthy).
- **single12k_cold:** not run (the server never became healthy).
- **GPU memory:** highest sysfs reading 21.26 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 3 samples at 30 s (none taken while the server was healthy).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
