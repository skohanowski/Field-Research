---
title: Qwen3.8-27B GPTQ on vLLM across two V620s, with and without MTP
date: 2026-11-08
outcome: partial
hardware: v620x2-vm
tags: [qwen3.8-27b, gptq, vllm, rdna2, tensor-parallel, mtp, speculative-decoding, v620]
summary: vLLM 0.31.0+rdna with GPTQ 4-bit on tensor parallel 2 decoded 44.4 t/s single-stream with MTP (2 drafts) and 24.7 t/s without, and four warm streams reached 68.7 t/s (MTP, one run) and 59.2 t/s (no MTP, one run); three of four MTP launches failed first, a second 37k prompt held the running stream at 0.25 t/s for about 76 s, and no quality run exists.
formerly: [E0007, E0008]
---

## Takeaway
Qwen3.8-27B GPTQ 4-bit runs on two V620s with vLLM 0.31.0+rdna at tensor parallel 2, and started once three launch settings were applied (every 27B launch attempt carried the preload, so whether it is needed for this model was not tested): preload the system `libamd_smi`, set `VLLM_RDNA_AR=0`, and use `--kv-cache-dtype auto` (see [entry 0001](../0001-vllm-rdna-zero-gpus/) for the first two). With MTP (2 draft tokens) a single stream decoded 44.4 t/s against 24.7 t/s without (about 1.8 times); four warm streams reached 68.7 t/s with MTP and 59.2 t/s without, one measured run each. MTP did not shorten the first token of a 12k prompt (15.2 s with, 15.0 s without), and when a second 37k-token prompt arrived the running stream fell to 0.25 t/s for about 76 s (measured with MTP only). Use MTP for single-stream work; do not expect either configuration to keep a running stream usable while a long prompt is prefilled next to it.
Confidence: one operator, one server instance per configuration, three single-stream seeds and one measured four-stream run each; no figure was independently checked, no quality run exists, and the two configurations were not run under identical conditions (see How we know).

## Setup
| label | engine, build | model | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| tp2-mtp | vLLM 0.31.0+rdna (V1 engine), image `vllm-rdna:v0.31.0-extras`, digest `sha256:16cbf6a0...f127`; source commit unknown | Qwen3.8-27B GPTQ 4-bit (file hashes unknown) | MTP, `num_speculative_tokens` 2 | 2 (tensor parallel 2) | kernel unknown at run time; amdgpu 7.1.9.31600000; torch 2.12.0+rocm7.14.0 (HIP 7.14.60850) in the container | no capture at run time; environment.md lists what run files record |
| tp2-no-mtp | same image and build | same model | no speculative decoding | 2 (tensor parallel 2) | same image; the run files do not record torch or kernel versions | no capture at run time |

Common flags: `--attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype auto --max-num-seqs 4 --max-num-batched-tokens 8192`, chunked prefill and prefix caching on, `HSA_ENABLE_SDMA=0`, `VLLM_RDNA_AR=0`, `LD_PRELOAD` of the system `libamd_smi`. Hardware: [v620x2-vm](../../hardware/v620x2-vm.md) (host kernel and hypervisor there were captured after the fact, 2026-11-10). The run-time files record no kernel and no hypervisor. Prompts were sized by characters (0.27 tokens per character) and the server counted 11402 to 11412 tokens for the nominal 12k and 37442 to 37449 for the nominal 40k.

## Results
Times are first-token seconds; "decode" is tokens per second per stream; "aggregate" is completion tokens over wall time including prefill.

| config | scenario | figures | status | source |
|---|---|---|---|---|
| tp2-mtp | launch 1, `--kv-cache-dtype int8` | rejected at argument parsing | failed (aborted) | runs/2026-11-08-tp2-mtp/results.jsonl (server_launch, attempt 1) |
| tp2-mtp | launch 2, fp8 KV, `VLLM_RDNA_AR` default | peer-access initialisation failed, then `invalid device ordinal` before model load | failed (aborted) | runs/2026-11-08-tp2-mtp/results.jsonl (server_launch, attempt 2) |
| tp2-mtp | launch 3, fp8 KV, `VLLM_RDNA_AR=0` | `RDNA_ATTN` rejected the fp8 KV cache | failed (aborted) | runs/2026-11-08-tp2-mtp/results.jsonl (server_launch, attempt 3) |
| tp2-mtp | launch 4, fp16 KV | served; engine init 592.4 s on this first start; KV cache 395,450 tokens (13.79 GiB per GPU); 27.03 GiB VRAM in use per GPU after boot | worked | runs/2026-11-08-tp2-mtp/results.jsonl (server_launch, attempt 4) |
| tp2-mtp | single stream, 12k prompt, cold, 3 seeds | first token 15.20 s (15.17 to 15.22); decode 44.37 t/s (43.84 to 44.83) | worked, unverified | runs/2026-11-08-tp2-mtp/results.jsonl (single12k_cold) |
| tp2-mtp | 4 streams, 12k prompt, warm, 1 measured run | aggregate 68.65 t/s over 21.8 s; decode median 24.72 t/s per stream (18.07 to 29.20); first token median 4.88 s | worked, unverified | runs/2026-11-08-tp2-mtp/results.jsonl (x4_warm) |
| tp2-mtp | 2 streams, 37k prompts, second sent at the first stream's first token, 2 seeds | second stream first token 76.53 s and 75.83 s; first stream 0.25 t/s while that prefill ran, 5.30 and 4.86 t/s over its whole reply | worked, unverified | runs/2026-11-08-tp2-mtp/results.jsonl (interference_2x40k_cold) |
| tp2-mtp | draft acceptance, whole run (15 requests) | 3586 of 5052 draft tokens accepted (71.0%); acceptance 0.81 at the first draft position, 0.61 at the second | worked, unverified | runs/2026-11-08-tp2-mtp/results.jsonl (spec_decode_acceptance) |
| tp2-no-mtp | single stream, 12k prompt, cold, 3 seeds | first token 15.05 s (15.00 to 15.06); decode 24.74 t/s (24.73 to 24.75) | worked, unverified | runs/2026-11-08-tp2-no-mtp/results.jsonl (single12k_cold) |
| tp2-no-mtp | 4 streams, 12k prompt, warm, 1 measured run | aggregate 59.20 t/s over 24.58 s; decode median 18.87 t/s per stream; first token 3.40 s (one stream 0.92 s) | worked, unverified | runs/2026-11-08-tp2-no-mtp/results.jsonl (x4_warm) |
| tp2-no-mtp | 2 streams, 37k prompts | not run; no source records why | not-run | runs/2026-11-08-tp2-no-mtp/run.md |
| both | single stream warm, 4 streams cold, aider subset, OpenCode probes | not run; no quality measurement exists for either configuration | not-run | runs/2026-11-08-tp2-mtp/run.md, runs/2026-11-08-tp2-no-mtp/run.md |

Memory without MTP (no results.jsonl cell; amd-smi reports `MB`, read here as MiB): KV cache 497,922 tokens (15.83 GiB per GPU), 26.64 GiB VRAM in use per GPU after boot and 28.05 GiB after the first request ([boot-excerpt.txt](runs/2026-11-08-tp2-no-mtp/artifacts/boot-excerpt.txt), [thermal-snapshots.txt](runs/2026-11-08-tp2-no-mtp/artifacts/thermal-snapshots.txt)). Engine init was 41.4 s on that start, but the compile-cache state of either start is not recorded, so the 592 s with MTP is not attributed to MTP.

## What went wrong
- **Three of four MTP launches failed.** `int8` KV is not a valid choice in this release, fp8 KV is rejected by the `RDNA_ATTN` backend, and the custom all-reduce failed on peer access because HIP reports none between the two V620s (`hipDeviceCanAccessPeer` 0 both ways, enable-peer call returned 101). The `invalid device ordinal` that followed the peer failure in launch 2 may be a consequence; that was not tested. `VLLM_RDNA_AR=0` (all-reduce through PyNCCL) let the start proceed. The no-MTP server started on its first attempt with these settings already applied.
- **A second long prompt stalls the running stream.** In both seeds the first stream produced about 19 tokens in the 76 s the second 37k prompt took to reach its first token. No interference cell was run without MTP, so whether this depends on MTP is unknown.
- **One odd stream.** In the no-MTP warm run, one of four streams had a 0.92 s first token and 16.97 t/s decode against 3.40 s and 18.85 to 18.89 t/s for the other three; the cause is not recorded.
- **No int8 KV cache and no quality run.** int8 KV was the intended setting, so fp16 KV is what was measured. No aider or other quality measurement was made on either configuration.

## How we know
- Each figure was recomputed from the saved client rows and checked against the raw client output of the session; no second party checked it.
- The MTP-to-no-MTP comparison is indicative only. The MTP server was the first start of its instance (engine init 592.4 s, of which 480.49 s was the initial profiling and warm-up run; its cause is not established), the no-MTP server was the fifth and last container start of the session 1220 s later, and the warm four-stream runs reused different amounts of cached prompt (10,400 tokens with MTP, 10,976 without) and produced different reply lengths (one stream of 296 tokens with MTP, one of 255 without).
- Acceptance counters cover all 15 requests of the MTP run (solo, four-stream and interference) and cannot be attributed to one scenario.
- Comparison with the llama.cpp results in [entry 0004](../0004-qwen-27b-llama-cpp-hip/) is not like for like: the engine, quantisation (GPTQ 4-bit against GGUF), GPU split, KV pool (shared 395,450 or 497,922 tokens against fixed slots) and prompt sizing all differ.
- Thermals stayed low (at most 53 C junction, 64 C memory and 117 W per GPU with MTP; 49 C, 58 C and 75 W without); throttle state was not captured.
- The benchmark client, wrapper, thermal guard and per-cell command lines were not saved, so the cells cannot be repeated from this folder alone.

## Sources
Per run: `run.md`, `environment.md`, `results.jsonl` and `artifacts/` under [runs/2026-11-08-tp2-mtp](runs/2026-11-08-tp2-mtp/run.md) and [runs/2026-11-08-tp2-no-mtp](runs/2026-11-08-tp2-no-mtp/run.md). Launch commands for both configurations: [procedure.md](procedure.md).

## Corrections
- 2026-11-18: no figure above changed; a same-night vLLM tensor-parallel-2 run with MTP (2 drafts) on 2026-11-17 is given as a reference row, not a controlled comparison, in [0010](../0010-qwen-27b-llama-cpp-backend-and-gpu-count/).
