---
status: unverified
---

# vllm-n2-kv16-len49152-nomtp

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder with `artifacts/analysis/analyze.py` of the entry, and none was independently verified. Started 2026-11-21 06:13:31 UTC.

## Purpose

N2, 16-bit KV without MTP at `--max-model-len` 49152 on ROCM_ATTN with `FULL_DECODE_ONLY`. Differs from last night's R5 of [entry 0014](../../../0014-vllm-fp8-kv-cache-rocm-attn-one-gpu/) (fp8, no MTP, 49152) in `--kv-cache-dtype` only on the launch line (`auto` here, `fp8` there); the derived attention block size and the KV capacity differ with it (784 against 1568 tokens), so it is not a strict one-variable test, and the night differs. Against `vllm-tp1-len49152-nomtp` of [entry 0013](../../../0013-agent-chains-vllm-prefill-budget-and-fit/) it differs in `--attention-backend RDNA_ATTN` and `VLLM_USE_RDNA2_FA=1` (absent and 0 here). One configuration of [entry 0015](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus `batch4_cold` (four cold requests of about 2.1k prompt tokens each, up to 600 output tokens, started together), `sample_t0` (one fixed prompt at temperature 0, text and hash saved) and `single40k_cold` (a cold prompt of about 40k tokens, one stream), described in the entry.

## Differences from the control and from procedure

- Attention backend: not set on the command line (`VLLM_USE_RDNA2_FA=0`, no `--attention-backend`); the log proves the selection (`artifacts/config_assert.txt`: the one selection line names ROCM_ATTN).
- Planned cells after a healthy start: warm-up, `single12k_cold`, `sample_t0` (no `batch4_cold`: MTP is off, and the plan runs that cell in every MTP run). Each benchmark call ran in the foreground under a timeout, with a thermal guard before every call.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- The server listened on the loopback address (published as `localhost`); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 191 s (`artifacts/healthy.time`); `Model loading took 19.02 GiB`; attention block size 784 tokens; `Available KV cache memory: 4.65 GiB`; `GPU KV cache size: 69,097 tokens`, `Maximum concurrency for 49,152 tokens per request: 1.41x` (`artifacts/server.log`); consumed memory (weights and non-torch) 19.62 GiB, peak activation 3.32 GiB, CUDA graph 0.43 GiB (the line `Actual usage is`). Configuration proof `PASS` (`artifacts/config_assert.txt`): engine `kv_cache_dtype=auto max_seq_len=49152 cudagraph_mode=FULL_DECODE_ONLY`, attention backend ROCM_ATTN selected by vLLM's override line, `GPU_MAX_HW_QUEUES=2` in the container, MTP off (`speculative_config=None`).
- **Graph capture:** 9 capture progress lines.
- **Cells:** single12k_cold rc=0 seeds_done=[0 1 2] of [0 1 2]; sample_t0 rc=0 seeds_done=[0] of [0] (`artifacts/cells_summary.txt`). Figures are in the entry's Results and in `results.jsonl`.
- **Harness run status `ok`** (`artifacts/status.txt`); no batch-of-four proof is needed with MTP off (`BATCH4=not required`).
- **GPU memory:** highest sysfs reading on the used card 29.01 GiB (29709 MiB) of 29.98 GiB (other card 0.02 GiB); 22 samples at 30 s, 15 of them with a healthy server. A lower bound.
- **Speculative decoding (whole run, includes warm-up and all cells):** drafted 0, accepted 0 (MTP off).
- **Kernel GPU events:** 0 event lines (`artifacts/kernel_events.txt`, `artifacts/kernel_log_since_launch.txt`); after the stop both cards read 16 MiB (`artifacts/after_kill.txt`).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; `docker_boot.log` (a copy of the start of `server.log`) and the kernel-message baseline files.
- The small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`). One line of `artifacts/memory_lines.txt` was cut by the harness in the middle of a multi-byte character, and the invalid bytes were replaced with U+FFFD.
