---
status: unverified
---

# a-b2048

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-18 23:03:22 UTC.

## Purpose

Control of the batch-size sweep: the llama.cpp defaults of this build, `-b 2048 -ub 512`, one GPU (card 02:00.0), HIP, MTP 3 drafts, four slots of 49152 tokens, q8_0 KV cache. One configuration of [entry 0012](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- This is not the setting of the same-model run of [entry 0010](../../../0010-qwen-27b-llama-cpp-backend-and-gpu-count/) (`-b 4096 -ub 1024`): both batch settings differ from it, so that entry's figures are a reference, not this control.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 22.2 s (`artifacts/healthy.time`); model buffer 15.68 GiB, KV buffer 6.375 GiB plus 0.750 GiB for the MTP draft context, recurrent-state buffer 2.338 GiB, compute buffer 0.895 GiB; `n_batch` 2048, `n_ubatch` 512 (`artifacts/server.log`).
- **single12k_cold (3 requests, seeds 0,1,2):** first token 29.00 s (28.70 to 29.17); decode 34.80 t/s (34.06 to 35.21); server prefill rate 416.5 t/s (413.9 to 420.9); prompt 12066 tokens evaluated, 0 reused.
- **single12k_warm (3 requests, seeds 1,2,3):** first token 1.53 s (1.53 to 1.53); decode 32.52 t/s (31.57 to 33.48); server prefill rate 342.9 t/s (342.4 to 343.9); prompt 514 tokens evaluated, 11552 reused.
- **x4_warm (3 calls, 12 streams):** aggregate 50.70 t/s (by call 50.70, 51.69, 40.95); per-stream first token 6.3 s (3.1 to 14.9); per-stream decode 17.12 t/s (14.43 to 20.41); 7 of 12 streams ended at the 400-token limit; prompt 516 tokens evaluated and 11555 reused per stream (median).
- **interference_2x40k, seed 0 [ok]:** the already-decoding stream decoded 0.501 t/s over the long prompt's prefill window (58.1 tokens in 116.0 s, coverage 1.00); the long prompt's first token came at 115.97 s (server prefill rate 348.3 t/s on 40348 tokens); the long prompt decoded 16.64 t/s afterwards.
- **interference_2x40k, seed 1 [ok]:** the already-decoding stream decoded 0.535 t/s over the long prompt's prefill window (62.1 tokens in 116.0 s, coverage 1.00); the long prompt's first token came at 116.00 s (server prefill rate 348.2 t/s on 40348 tokens); the long prompt decoded 14.96 t/s afterwards.
- **GPU memory:** highest sysfs reading 26.64 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 33 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
