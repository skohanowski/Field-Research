---
status: unverified
---

# a-b128

Run status is `unverified`: the harness status was `partial` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-18 23:53:51 UTC.

## Purpose

`-b 128 -ub 128`: `-b` and `-ub` moved together against the control. One configuration of [entry 0012](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- The command line differs from `a-b2048` in the `-b` and `-ub` tokens. The harness marked the run `partial` because both interference rows of the already-decoding stream were `window_partial` (see Outcome).
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 12.1 s (`artifacts/healthy.time`); model buffer 15.68 GiB, KV buffer 6.375 GiB plus 0.750 GiB for the MTP draft context, recurrent-state buffer 2.338 GiB, compute buffer 0.786 GiB; `n_batch` 128, `n_ubatch` 128 (`artifacts/server.log`).
- **single12k_cold (3 requests, seeds 0,1,2):** first token 35.33 s (35.29 to 35.35); decode 34.32 t/s (33.37 to 35.63); server prefill rate 341.8 t/s (341.6 to 342.3); prompt 12066 tokens evaluated, 0 reused.
- **single12k_warm (3 requests, seeds 1,2,3):** first token 0.65 s (0.65 to 0.65); decode 34.11 t/s (34.06 to 34.24); server prefill rate 202.6 t/s (202.2 to 204.5); prompt 126 tokens evaluated, 11940 reused.
- **x4_warm (3 calls, 12 streams):** aggregate 56.18 t/s (by call 56.18, 57.70, 50.05); per-stream first token 2.9 s (1.3 to 8.5); per-stream decode 17.17 t/s (15.48 to 19.76); 7 of 12 streams ended at the 400-token limit; prompt 126 tokens evaluated and 11943 reused per stream (median).
- **interference_2x40k, seed 0 [window_partial]:** the already-decoding stream decoded 5.533 t/s over the long prompt's prefill window (531.0 tokens in 96.0 s, coverage 0.61); the long prompt's first token came at 156.93 s (server prefill rate 257.3 t/s on 40348 tokens); the long prompt decoded 27.03 t/s afterwards. The neighbour finished its reply (533 tokens) before the long prompt's first token, so the row is `window_partial` and is not comparable with full-window rows.
- **interference_2x40k, seed 1 [window_partial]:** the already-decoding stream decoded 5.599 t/s over the long prompt's prefill window (553.0 tokens in 98.8 s, coverage 0.63); the long prompt's first token came at 157.75 s (server prefill rate 256.0 t/s on 40348 tokens); the long prompt decoded 27.02 t/s afterwards. The neighbour finished its reply (555 tokens) before the long prompt's first token, so the row is `window_partial` and is not comparable with full-window rows.
- **GPU memory:** highest sysfs reading 26.59 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 38 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
