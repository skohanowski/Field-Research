---
status: unverified
---

# vllm-n1-kv16-len12800-cgnone

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder with `artifacts/analysis/analyze.py` of the entry, and none was independently verified. Started 2026-11-21 05:53:57 UTC.

## Purpose

N1, 16-bit KV with MTP 2 at `--max-model-len` 12800 on ROCM_ATTN with CUDA graphs off (`cudagraph_mode` NONE). Differs from last night's R1 of [entry 0014](../../../0014-vllm-fp8-kv-cache-rocm-attn-one-gpu/) (the failed 16-bit MTP launch) in `cudagraph_mode` only (`FULL_DECODE_ONLY` there, `NONE` here; token diff of `artifacts/docker_cmd.txt` against that run's file); the night, the run order and the compile-cache state also differ. Differs from N5 in the KV dtype only. One configuration of [entry 0015](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus `batch4_cold` (four cold requests of about 2.1k prompt tokens each, up to 600 output tokens, started together), `sample_t0` (one fixed prompt at temperature 0, text and hash saved) and `single40k_cold` (a cold prompt of about 40k tokens, one stream), described in the entry.

## Differences from the control and from procedure

- Attention backend: not set on the command line (`VLLM_USE_RDNA2_FA=0`, no `--attention-backend`); the log proves the selection (`artifacts/config_assert.txt`: the one selection line names ROCM_ATTN).
- Planned cells after a healthy start: warm-up, `single12k_cold`, `sample_t0`, `batch4_cold`. Each benchmark call ran in the foreground under a timeout, with a thermal guard before every call.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- The server listened on the loopback address (published as `localhost`); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 211 s (`artifacts/healthy.time`); `Model loading took 19.05 GiB`; attention block size 800 tokens; `Available KV cache memory: 5.13 GiB`; `GPU KV cache size: 44,800 tokens`, `Maximum concurrency for 12,800 tokens per request: 3.50x` (`artifacts/server.log`); consumed memory (weights and non-torch) 19.91 GiB, peak activation 2.54 GiB, CUDA graph 0.00 GiB (the line `Actual usage is`). Configuration proof `PASS` (`artifacts/config_assert.txt`): engine `kv_cache_dtype=auto max_seq_len=12800 cudagraph_mode=NONE`, attention backend ROCM_ATTN selected by vLLM's override line, `GPU_MAX_HW_QUEUES=2` in the container, MTP 2 draft tokens.
- **Graph capture:** 0 capture progress lines; the log has the warning that decoder capture is skipped because `cudagraph_mode` is `NONE`.
- **Cells:** single12k_cold rc=0 seeds_done=[0 1 2] of [0 1 2]; sample_t0 rc=0 seeds_done=[0] of [0]; batch4_cold rc=0 seeds_done=[0] of [0] (`artifacts/cells_summary.txt`). Figures are in the entry's Results and in `results.jsonl`.
- **Harness run status `ok`** (`artifacts/status.txt`), including the proof of the batch of four (`BATCH4=PROVEN` in `artifacts/config_assert.txt`).
- **GPU memory:** highest sysfs reading on the used card 28.89 GiB (29587 MiB) of 29.98 GiB (other card 0.02 GiB); 38 samples at 30 s, 31 of them with a healthy server. A lower bound.
- **Speculative decoding (whole run, includes warm-up and all cells):** drafted 2,618, accepted 1,859, 71.0 percent.
- **Kernel GPU events:** 0 event lines (`artifacts/kernel_events.txt`, `artifacts/kernel_log_since_launch.txt`); after the stop both cards read 16 MiB (`artifacts/after_kill.txt`).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; `docker_boot.log` (a copy of the start of `server.log`) and the kernel-message baseline files.
- The small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`).
