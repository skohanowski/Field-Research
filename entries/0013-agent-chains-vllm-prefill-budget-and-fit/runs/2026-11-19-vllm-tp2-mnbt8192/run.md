---
status: unverified
---

# vllm-tp2-mnbt8192

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 03:56:03 UTC.

## Purpose

Control of the vLLM prefill-budget test on two GPUs (tensor parallel 2): `--max-num-batched-tokens 8192`, MTP 2 drafts, `--max-model-len 131072`, running the 40k interference cell (the 2026-11-17 reference run of entry 0010 did not run it). One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- Differs from the vLLM reference launch of entry 0010 in plain `docker run` without `sudo` only, per the plan; not diffed by the author against that entry's `docker_cmd.txt`.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 115 s; `Model loading took 10.62 GiB`, available KV cache 15.05 GiB, GPU KV cache 431,941 tokens; consumed memory (weights and non-torch) 11.11 GiB, peak activation 1.42 GiB, CUDA graph 0.31 GiB (`artifacts/server.log`).
- **interference_2x40k, seed 0 [ok]:** the already-decoding stream decoded 0.245 t/s over the long prompt's prefill window (18.7 tokens in 76.3 s, coverage 1.00); the long prompt's first token came at 76.28 s (37,489 prompt tokens by the server's usage count); the neighbour's longest gap between chunks inside the window was 19.88 s (8 chunks); the long prompt decoded 26.30 t/s afterwards.
- **interference_2x40k, seed 1 [ok]:** the already-decoding stream decoded 0.258 t/s over the long prompt's prefill window (19.6 tokens in 76.0 s, coverage 1.00); the long prompt's first token came at 75.99 s (37,489 prompt tokens by the server's usage count); the neighbour's longest gap between chunks inside the window was 19.89 s (8 chunks); the long prompt decoded 27.44 t/s afterwards.
- **GPU memory:** highest sysfs reading 28.7 GiB on the used card of 29.98 GiB (other card 28.7 GiB), 18 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
