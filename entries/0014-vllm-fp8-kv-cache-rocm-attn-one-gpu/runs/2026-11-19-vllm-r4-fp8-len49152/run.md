---
status: unverified
---

# vllm-r4-fp8-len49152

Run status is `unverified`: the harness status was `failed` (`artifacts/status.txt`; for R1 to R4 its reason text is a C++ stack-frame line, not the cause), every figure below was recomputed from the raw client rows and server logs by the author of this folder with `artifacts/analysis/analyze.py` of the entry, and none was independently verified. Started 2026-11-19 23:47:38 UTC.

## Purpose

fp8 KV cache with MTP 2 at `--max-model-len 49152` on ROCM_ATTN. Differs from R3 in `--max-model-len` only (49152 against 48000). The plan expected this length to be marginal. One configuration of [entry 0014](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus `sample_t0` (one fixed prompt at temperature 0, text and hash saved) described in the entry.

## Differences from the control and from procedure

- Attention backend not set on the command line: `VLLM_USE_RDNA2_FA=0` and no `--attention-backend`; the log proves the selection (`artifacts/config_assert.txt`, `ASSERT=PASS`: engine `kv_cache_dtype=fp8 max_seq_len=49152` and the one selection line names ROCM_ATTN).
- Planned cells after a healthy start: warm-up, `single12k_cold`, `sample_t0`, `interference_2x40k`. Each benchmark call ran in the foreground under a timeout (580 s; 1500 s for `interference_2x40k`), with a thermal guard before every seed.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- The server listened on the loopback address (published as `localhost`); the client addressed it on the local host.

## Outcome

- **Server start: failed in boot, not healthy.** Launched 23:47:38 UTC; `EngineCore failed to start` at 23:50:46 (`artifacts/server.log` line 109), poll saw the container die at 23:50:49 (`artifacts/timeline.log`). `Model loading took 20.98 GiB`; block size 1600 tokens. Main-model graph capture took 1 min 24 s, then `Capturing model for speculator...` (line 92) and the same abort (line 107): `Available Free mem : 5710 MB ... kernel: _fwd_kernel`, private_seg_size 29444, group_seg_size 65536; `too many resources requested for launch` (line 114). No KV sizing, `DOES NOT FIT` or estimated-maximum line, so whether MTP at 49152 with an fp8 cache fits was not decided.
- **warm-up, single12k_cold, sample_t0, interference_2x40k:** not run (the server never became healthy).
- **GPU memory:** boot readings only (none taken while the server was healthy): highest sysfs reading 24.35 GiB (24937 MiB) on the used card of 29.98 GiB (other card 0.02 GiB).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; `docker_boot.log` (a copy of the start of `server.log`) and the kernel-message baseline files.
- The small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`).
