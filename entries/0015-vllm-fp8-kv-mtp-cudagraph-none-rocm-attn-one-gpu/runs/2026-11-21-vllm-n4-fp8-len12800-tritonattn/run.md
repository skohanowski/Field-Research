---
status: unverified
---

# vllm-n4-fp8-len12800-tritonattn

Run status is `unverified`: the harness status was `failed` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder with `artifacts/analysis/analyze.py` of the entry, and none was independently verified. Started 2026-11-21 06:46:10 UTC.

## Purpose

N4, fp8 KV with MTP 2 at 12800 on TRITON_ATTN (`--attention-backend TRITON_ATTN`) with `FULL_DECODE_ONLY`. Differs from last night's R2 of [entry 0014](../../../0014-vllm-fp8-kv-cache-rocm-attn-one-gpu/) (fp8, MTP 2, 12800, failed in boot) in the `--attention-backend TRITON_ATTN` flag only (token diff); the night, the run order and the compile-cache state also differ. The harness table compares it with R1 instead, which makes two changes. One configuration of [entry 0015](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus `batch4_cold` (four cold requests of about 2.1k prompt tokens each, up to 600 output tokens, started together), `sample_t0` (one fixed prompt at temperature 0, text and hash saved) and `single40k_cold` (a cold prompt of about 40k tokens, one stream), described in the entry.

## Differences from the control and from procedure

- Attention backend: set by the `--attention-backend TRITON_ATTN` flag.
- Planned cells after a healthy start: warm-up, `single12k_cold`, `sample_t0`, `batch4_cold`. Each benchmark call ran in the foreground under a timeout, with a thermal guard before every call.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- The server listened on the loopback address (published as `localhost`); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 120 s (`artifacts/healthy.time`); `Model loading took 20.98 GiB`; attention block size 1600 tokens; `Available KV cache memory: 2.29 GiB`; `GPU KV cache size: 28,160 tokens`, `Maximum concurrency for 12,800 tokens per request: 2.20x` (`artifacts/server.log`); consumed memory (weights and non-torch) 21.85 GiB, peak activation 3.45 GiB, CUDA graph 0.47 GiB (the line `Actual usage is`). Configuration proof `UNPROVEN` (`artifacts/config_assert.txt`): engine `kv_cache_dtype=fp8 max_seq_len=12800 cudagraph_mode=FULL_DECODE_ONLY`, attention backend TRITON_ATTN selected by the `--attention-backend` flag, `GPU_MAX_HW_QUEUES=2` in the container, MTP 2 draft tokens.
- **Graph capture:** 23 capture progress lines.
- **Cells:** single12k_cold rc=0 seeds_done=[0 1 2] of [0 1 2]; sample_t0 rc=0 seeds_done=[0] of [0]; batch4_cold rc=0 seeds_done=[0] of [0] (`artifacts/cells_summary.txt`). Figures are in the entry's Results and in `results.jsonl`.
- **Harness run status `failed`:** `CONFIG NOT PROVEN (UNPROVEN: the batch-of-four cell completed but four requests decoding together with the draft head active is not proven ...)`. The reason text in `artifacts/status.txt` is exactly 600 characters and stops at `kernel GPU events`, without the `: none` the harness appends after it; `artifacts/kernel_events.txt` has no event line. Only the batch-of-four proof failed: the other configuration items were proven, the server booted, and the three cells ended with `rc=0` and valid rows.
- **GPU memory:** highest sysfs reading on the used card 26.85 GiB (27494 MiB) of 29.98 GiB (other card 0.02 GiB); 13 samples at 30 s, 9 of them with a healthy server. A lower bound.
- **Speculative decoding (whole run, includes warm-up and all cells):** drafted 2,592, accepted 1,885, 72.7 percent.
- **Kernel GPU events:** 0 event lines (`artifacts/kernel_events.txt`, `artifacts/kernel_log_since_launch.txt`); after the stop both cards read 16 MiB (`artifacts/after_kill.txt`).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; `docker_boot.log` (a copy of the start of `server.log`) and the kernel-message baseline files.
- The small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`).
