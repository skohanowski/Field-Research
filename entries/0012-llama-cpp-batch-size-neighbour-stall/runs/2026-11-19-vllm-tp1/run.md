---
status: unverified
---

# vllm-tp1

Run status is `unverified`: the harness status was `failed` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 00:13:01 UTC.

## Purpose

Does the 27B GPTQ model start under vLLM on one GPU (card 02:00.0) with the settings of the two-GPU reference run, `--max-model-len 131072`? One configuration of [entry 0012](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- Differs from the vLLM reference launch of entry 0010 in `--tensor-parallel-size 2` -> 1, the visible-device variables (`ROCR_VISIBLE_DEVICES=1`, `HIP_VISIBLE_DEVICES=0`) and plain `docker run` without `sudo` (`artifacts/docker_cmd.txt`).
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start: failed (did not fit).** At `--max-model-len 131072` vLLM needed 9.13 GiB of KV cache and had 1.58 GiB; its own estimate of the maximum model length was **14400** tokens (the harness's `status.txt` cut this number short). `Model loading took 20.98 GiB`; the log line `Available KV cache memory` read 1.64 GiB (`artifacts/server.log`).
- **warmup:** not run (the server never became healthy).
- **single12k_cold:** not run (the server never became healthy).
- **single12k_warm:** not run (the server never became healthy).
- **single12k_exact_repeat:** not run (the server never became healthy).
- **x4_cold:** not run (the server never became healthy).
- **x4_warm:** not run (the server never became healthy).
- **interference_2x40k:** not run (the server never became healthy).
- **GPU memory:** highest sysfs reading 27.51 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 21 samples at 30 s (none taken while the server was healthy).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
