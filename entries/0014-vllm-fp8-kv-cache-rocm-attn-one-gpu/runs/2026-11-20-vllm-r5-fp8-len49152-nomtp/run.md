---
status: unverified
---

# vllm-r5-fp8-len49152-nomtp

Run status is `unverified`: the harness status was `partial` (`artifacts/status.txt`; for R1 to R4 its reason text is a C++ stack-frame line, not the cause), every figure below was recomputed from the raw client rows and server logs by the author of this folder with `artifacts/analysis/analyze.py` of the entry, and none was independently verified. Started 2026-11-20 00:02:39 UTC.

## Purpose

fp8 KV cache without MTP at `--max-model-len 49152` on ROCM_ATTN. Differs from R4 in the absence of `--speculative-config` only (token diff of `artifacts/docker_cmd.txt`). One configuration of [entry 0014](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus `sample_t0` (one fixed prompt at temperature 0, text and hash saved) described in the entry.

## Differences from the control and from procedure

- Attention backend not set on the command line: `VLLM_USE_RDNA2_FA=0` and no `--attention-backend`; the log proves the selection (`artifacts/config_assert.txt`, `ASSERT=PASS`: engine `kv_cache_dtype=fp8 max_seq_len=49152` and the one selection line names ROCM_ATTN).
- Planned cells after a healthy start: warm-up, `single12k_cold`, `sample_t0`, `interference_2x40k`. Each benchmark call ran in the foreground under a timeout (580 s; 1500 s for `interference_2x40k`), with a thermal guard before every seed.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- The server listened on the loopback address (published as `localhost`); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 196 s (`artifacts/healthy.time`); `Model loading took 19.02 GiB`; `Available KV cache memory: 4.65 GiB`; `GPU KV cache size: 125,466 tokens`, `Maximum concurrency for 49,152 tokens per request: 2.55x` (`artifacts/server.log` lines 55, 71, 73); consumed memory (weights and non-torch) 19.62 GiB, peak activation 3.32 GiB, CUDA graph 0.48 GiB (line 84); `speculative_config=None` in the engine line (line 29). The same line 84 says `--kv-cache-memory` of 4.02 GiB would fit the 0.92 target and 6.39 GiB would fully use the GPU memory; 4.65 GiB was in use.
- **single12k_cold (3 requests, seeds 0, 1, 2; cold, 0 cached tokens):** first token 44.36 s (44.27 to 44.39); decode 4.51 t/s (4.508 to 4.510); prompt 11402 to 11406 tokens by the server's usage count; derived prefill rate 257.1 tok/s (256.9 to 257.6), prompt tokens divided by first-token time, a lower bound (the server reports none).
- **sample_t0 (one request, temperature 0):** 94 completion tokens, finish `stop`, prompt 5,880 tokens, first token 17.17 s, total 30.14 s; prompt sha256 `158d1b88218d758b...`, output sha256 `0a8c8ef03d684a65...` (251 characters, `artifacts/cells/sample_t0/sample_t0_output_seed0.txt`).
- **interference_2x40k: aborted.** Seed 0 was killed by the harness's 1500 s per-seed bound (`bench_rc.txt`: `seed0 rc=124`), 00:13:42 to 00:38:42 UTC; `bench.jsonl` is empty (0 bytes); seed 1 was never started (`artifacts/cells_summary.txt`: `seeds_done=[] of [0 1]`). Server-log observations are in the entry's Results.
- **GPU memory:** highest sysfs reading 29.01 GiB (29703 MiB) on the used card of 29.98 GiB, first seen at 00:06:15 (healthy); other card 0.02 GiB; 72 samples at 30 s, 65 of them with a healthy server.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; `docker_boot.log` (a copy of the start of `server.log`) and the kernel-message baseline files.
- The small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); one line of `artifacts/memory_lines.txt` was cut by the harness in the middle of a multi-byte character, and the invalid bytes were replaced with U+FFFD.
