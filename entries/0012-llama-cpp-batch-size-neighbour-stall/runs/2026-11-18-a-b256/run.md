---
status: unverified
---

# a-b256

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-18 23:36:35 UTC.

## Purpose

`-b 256 -ub 256`: `-b` and `-ub` moved together against the control (a physical batch cannot exceed the logical one). One configuration of [entry 0012](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- The command line differs from `a-b2048` in the `-b` and `-ub` tokens.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 12.1 s (`artifacts/healthy.time`); model buffer 15.68 GiB, KV buffer 6.375 GiB plus 0.750 GiB for the MTP draft context, recurrent-state buffer 2.338 GiB, compute buffer 0.822 GiB; `n_batch` 256, `n_ubatch` 256 (`artifacts/server.log`).
- **single12k_cold (3 requests, seeds 0,1,2):** first token 31.11 s (30.97 to 31.14); decode 34.89 t/s (34.28 to 35.62); server prefill rate 388.1 t/s (387.9 to 390.1); prompt 12066 tokens evaluated, 0 reused.
- **single12k_warm (3 requests, seeds 1,2,3):** first token 0.94 s (0.93 to 0.94); decode 34.56 t/s (34.42 to 34.97); server prefill rate 280.8 t/s (278.8 to 281.3); prompt 254 tokens evaluated, 11812 reused.
- **x4_warm (3 calls, 12 streams):** aggregate 56.67 t/s (by call 58.40, 56.67, 55.39); per-stream first token 3.7 s (1.8 to 4.8); per-stream decode 16.89 t/s (15.16 to 19.47); 4 of 12 streams ended at the 400-token limit; prompt 254 tokens evaluated and 11816 reused per stream (median).
- **interference_2x40k, seed 0 [ok]:** the already-decoding stream decoded 3.293 t/s over the long prompt's prefill window (456.9 tokens in 138.7 s, coverage 1.00); the long prompt's first token came at 138.72 s (server prefill rate 291.1 t/s on 40348 tokens); the long prompt decoded 23.91 t/s afterwards.
- **interference_2x40k, seed 1 [ok]:** the already-decoding stream decoded 3.263 t/s over the long prompt's prefill window (452.8 tokens in 138.8 s, coverage 1.00); the long prompt's first token came at 138.76 s (server prefill rate 291.0 t/s on 40348 tokens); the long prompt decoded 22.23 t/s afterwards.
- **GPU memory:** highest sysfs reading 26.41 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 34 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
