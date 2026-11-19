---
status: unverified
---

# vllm-tp2-mnbt2048

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 04:11:04 UTC.

## Purpose

The same launch with `--max-num-batched-tokens 2048`. One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- The command line differs from `vllm-tp2-mnbt8192` in that value only (`artifacts/docker_cmd.txt`). The compile-cache state differed: `vllm-tp2-mnbt8192` loaded its compiled graphs from the cache (`torch.compile took 0.39 s`), this run compiled them (22.51 s); it also ran 15 minutes later (`artifacts/server.log`).
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 120 s; `Model loading took 10.62 GiB`, available KV cache 14.42 GiB, GPU KV cache 413,323 tokens; consumed memory (weights and non-torch) 11.28 GiB, peak activation 1.88 GiB, CUDA graph 0.31 GiB (`artifacts/server.log`).
- **interference_2x40k, seed 0 [ok]:** the already-decoding stream decoded 0.833 t/s over the long prompt's prefill window (65.8 tokens in 79.0 s, coverage 1.00); the long prompt's first token came at 78.99 s (37,489 prompt tokens by the server's usage count); the neighbour's longest gap between chunks inside the window was 4.68 s (26 chunks); the long prompt decoded 25.78 t/s afterwards.
- **interference_2x40k, seed 1 [ok]:** the already-decoding stream decoded 0.783 t/s over the long prompt's prefill window (61.9 tokens in 79.0 s, coverage 1.00); the long prompt's first token came at 79.03 s (37,489 prompt tokens by the server's usage count); the neighbour's longest gap between chunks inside the window was 4.69 s (26 chunks); the long prompt decoded 26.23 t/s afterwards.
- **GPU memory:** highest sysfs reading 26.89 GiB on the used card of 29.98 GiB (other card 26.89 GiB), 19 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
