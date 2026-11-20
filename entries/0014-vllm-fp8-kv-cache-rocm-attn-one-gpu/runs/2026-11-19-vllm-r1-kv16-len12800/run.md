---
status: unverified
---

# vllm-r1-kv16-len12800

Run status is `unverified`: the harness status was `failed` (`artifacts/status.txt`; for R1 to R4 its reason text is a C++ stack-frame line, not the cause), every figure below was recomputed from the raw client rows and server logs by the author of this folder with `artifacts/analysis/analyze.py` of the entry, and none was independently verified. Started 2026-11-19 23:02:36 UTC.

## Purpose

The 16-bit control on the generic attention backend: the same launch as last night's `vllm-tp1-len12800` of entry 0013 (MTP 2, `--max-model-len 12800`, `--kv-cache-dtype auto`) without `--attention-backend RDNA_ATTN` and with `VLLM_USE_RDNA2_FA=0` in place of `=1`, so vLLM selects ROCM_ATTN. Against R2 it differs in the KV dtype only; against last night's run it differs in the backend selection (and in compile-cache state and run order). One configuration of [entry 0014](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus `sample_t0` (one fixed prompt at temperature 0, text and hash saved) described in the entry.

## Differences from the control and from procedure

- Attention backend not set on the command line: `VLLM_USE_RDNA2_FA=0` and no `--attention-backend`; the log proves the selection (`artifacts/config_assert.txt`, `ASSERT=PASS`: engine `kv_cache_dtype=auto max_seq_len=12800` and the one selection line names ROCM_ATTN).
- Planned cells after a healthy start: warm-up, `single12k_cold`, `sample_t0`. Each benchmark call ran in the foreground under a timeout (580 s; 1500 s for `interference_2x40k`), with a thermal guard before every seed.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- The server listened on the loopback address (published as `localhost`); the client addressed it on the local host.

## Outcome

- **Server start: failed in boot, not healthy.** Launched 2026-11-19 23:02:36 UTC; the engine logged `EngineCore failed to start` at 23:05:34 (`artifacts/server.log` line 108) and the poll saw the container die at 23:05:38 (`artifacts/poll.out`). `Model loading took 20.98 GiB`; attention block size 800 tokens (line 69); the main-model CUDA graphs (FULL, 2 of 2) were captured (line 90), then `Capturing model for speculator...` (line 91), then the runtime aborted (line 106): `HSA_STATUS_ERROR_OUT_OF_RESOURCES ... Available Free mem : 5678 MB ... kernel: _fwd_kernel` with dispatch grid [512, 24, 1], workgroup [128, 1, 1], private_seg_size 29944, group_seg_size 65536. The error text is `CUDA error: too many resources requested for launch` (`hipErrorLaunchOutOfResources`, lines 114 and 115). No `Available KV cache memory`, `GPU KV cache size`, `DOES NOT FIT` or estimated-maximum line exists.
- **warm-up, single12k_cold, sample_t0:** not run (the server never became healthy).
- **GPU memory:** boot readings only (none taken while the server was healthy): highest sysfs reading 24.12 GiB (24701 MiB) on the used card of 29.98 GiB (other card 0.02 GiB).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; `docker_boot.log` (a copy of the start of `server.log`) and the kernel-message baseline files.
- The small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`).
