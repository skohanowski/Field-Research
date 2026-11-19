---
status: unverified
---

# a-b512

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-18 23:20:00 UTC.

## Purpose

One variable against the control: `-b 512` (`-ub 512`, so only `-b` moved against `a-b2048`). One configuration of [entry 0012](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- The command line differs from `a-b2048` in the `-b` token only.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 12.1 s (`artifacts/healthy.time`); model buffer 15.68 GiB, KV buffer 6.375 GiB plus 0.750 GiB for the MTP draft context, recurrent-state buffer 2.338 GiB, compute buffer 0.895 GiB; `n_batch` 512, `n_ubatch` 512 (`artifacts/server.log`).
- **single12k_cold (3 requests, seeds 0,1,2):** first token 29.02 s (28.90 to 29.03); decode 34.06 t/s (33.36 to 35.45); server prefill rate 416.2 t/s (416.0 to 418.1); prompt 12066 tokens evaluated, 0 reused.
- **single12k_warm (3 requests, seeds 1,2,3):** first token 1.53 s (1.52 to 1.53); decode 34.25 t/s (33.61 to 34.78); server prefill rate 340.5 t/s (338.7 to 341.2); prompt 510 tokens evaluated, 11556 reused.
- **x4_warm (3 calls, 12 streams):** aggregate 51.66 t/s (by call 51.66, 51.24, 52.51); per-stream first token 6.3 s (2.9 to 6.8); per-stream decode 16.34 t/s (14.76 to 20.59); 6 of 12 streams ended at the 400-token limit; prompt 512 tokens evaluated and 11560 reused per stream (median).
- **interference_2x40k, seed 0 [ok]:** the already-decoding stream decoded 1.829 t/s over the long prompt's prefill window (224.4 tokens in 122.7 s, coverage 1.00); the long prompt's first token came at 122.71 s (server prefill rate 329.1 t/s on 40348 tokens); the long prompt decoded 18.26 t/s afterwards.
- **interference_2x40k, seed 1 [ok]:** the already-decoding stream decoded 1.829 t/s over the long prompt's prefill window (224.4 tokens in 122.7 s, coverage 1.00); the long prompt's first token came at 122.68 s (server prefill rate 329.2 t/s on 40348 tokens); the long prompt decoded 14.74 t/s afterwards.
- **GPU memory:** highest sysfs reading 26.64 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 33 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
