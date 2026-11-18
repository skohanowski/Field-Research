# Procedure

Two configurations, one section each. The cell names (`single12k_cold`, `x4_warm`) are those of [method/README.md](../../method/README.md). Set `RUN_DIR`, `MODEL_DIR`, `STATE_DIR` and `CONTAINER_HF_CACHE` (the Hugging Face cache path inside the container; the as-run value was the container user's default cache directory) to your own values; the launcher copies are parameterised.

## tp2-mtp (formerly E0007 procedure.md)

### Configuration

- Model: Qwen3.8-27B, GPTQ 4-bit, served under the name `local-qwen-3.8-27b`; the model's own multi-token-prediction head drafts (`Qwen3_5MTP`). The model files are mounted read-only at `/model`.
- Engine: vLLM 0.31.0+rdna (V1 engine) in the container image `docker.io/blivioniag/vllm-rdna:v0.31.0-extras`, digest `sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127`.
- Hardware: two AMD Radeon Pro V620 (gfx1030); the model is split across both with tensor parallel size 2. Both GPUs are visible to the container (`HIP_VISIBLE_DEVICES=0,1`).
- Speculative decoding: `{"method":"mtp","num_speculative_tokens":2}`.
- Attention backend `RDNA_ATTN`, dtype float16, KV cache dtype `auto` (fp16), `--gpu-memory-utilization 0.92`.
- Slots and context: `--max-num-seqs 4`, `--max-model-len 131072`, `--max-num-batched-tokens 8192`, chunked prefill and prefix caching on. The server holds 395,450 KV tokens (about 3.0 full-length sequences).
- SDMA: `HSA_ENABLE_SDMA=0` is set in the container environment (see `start_vllm.sh`).

### Launch

Launcher: `runs/2026-11-08-tp2-mtp/artifacts/start_vllm.sh` (parameterised copy of the as-run script; the as-run script is not stored). The as-run arguments are in `runs/2026-11-08-tp2-mtp/artifacts/launch-args-as-run.json`.

```
MTP=2 KVD=auto RUN_DIR=$RUN_DIR MODEL_DIR=$MODEL_DIR STATE_DIR=$STATE_DIR CONTAINER_HF_CACHE=$CONTAINER_HF_CACHE ./start_vllm.sh
```

The container runs `vllm serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype auto --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching --enable-prompt-tokens-details --language-model-only --skip-mm-profiling --compilation-config '{"mode":3,"cudagraph_mode":"FULL_DECODE_ONLY"}' --speculative-config '{"method":"mtp","num_speculative_tokens":2}'`.

Three settings differ from the stock launch script of the image and were all in place when the server started (every 27B launch attempt carried the preload, so whether it is needed for this model was not tested; attempts 2 and 3 failed without the other two):

- `LD_PRELOAD` of the system `libamd_smi` (`/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0` in the container). Importing torch loads a second, pip-bundled `libamd_smi`; with it loaded `amdsmi_get_processor_handles()` returns 0 handles and `torch.cuda.device_count()` returns 0, although `hipGetDeviceCount` returns 2 (`runs/2026-11-08-tp2-mtp/artifacts/amdsmi-order.txt`).
- `VLLM_RDNA_AR=0`. HIP reports no peer access between the two GPUs (`runs/2026-11-08-tp2-mtp/artifacts/peer-probe.txt`); the custom all-reduce initialisation failed on the peer-access call, and a later torch call failed with `invalid device ordinal` (attempt 2: the speculator input-buffer allocation, `runs/2026-11-08-tp2-mtp/artifacts/attempts-2-3-errors.txt`). Whether the first failure causes the second was not tested. With the flag at 0, all-reduce uses PyNCCL and the start proceeded.
- `--kv-cache-dtype auto`. `int8` is not a valid choice in 0.31; `fp8` is rejected by `RDNA_ATTN` (`runs/2026-11-08-tp2-mtp/artifacts/attempt1-int8-error.log`, `runs/2026-11-08-tp2-mtp/artifacts/attempts-2-3-errors.txt`).

Engine initialisation took 592.40 s on this start, of which the log counts 38.27 s as compilation and 480.49 s as the initial profiling and warm-up run (`runs/2026-11-08-tp2-mtp/artifacts/boot-excerpt.txt`). The no-MTP start took 41.40 s (22.12 s compilation). What made the MTP start slow was not established, so a restart with MTP may or may not boot faster.

### Workload

The client `bench_conc.py` (not included) was called once per seed in the foreground, with `--vllm --no-think --tokens-per-char 0.27`. Calls are reconstructed in `runs/2026-11-08-tp2-mtp/artifacts/bench-commands.txt`:

- `single12k_cold`: one stream, 12000 nominal prompt tokens, up to 600 output tokens, seeds 0, 1, 2.
- `x4_warm`: four streams, 12000 nominal prompt tokens, up to 400 output tokens, two runs in one call.
- `interference_2x40k_cold`: two streams, 40000 nominal prompt tokens, up to 1500 output tokens; the second stream starts when the first emits its first token. Seeds 0, 1.

### Deviations from the cell definitions in method/README.md

- Prompts were sized by a characters-per-token ratio, not the server tokenizer. The server counted 11402 to 11411 and 37442 to 37449 prompt tokens.
- `x4_warm` has one measured run in place of three seeds; `single12k_warm`, `x4_cold`, the aider cell and the OpenCode probes were not run.
- `interference_2x40k_cold` is not defined in method/README.md.
- Slots are 4 and the context is 131072 tokens for the server (about 395k KV tokens shared), not 4 slots of 49152 tokens.
- Only the client-side throughput of each request is recorded; there is no server-side prompt or decode timing in the rows (`prompt_n`, `cache_n` and `predicted_ms` are null in `runs/2026-11-08-tp2-mtp/artifacts/client-rows.jsonl`). Cache reuse is read from `usage.prompt_tokens_details.cached_tokens`.
- Order is fixed: this configuration ran before the configuration without MTP, on the same container image and host state.

## tp2-no-mtp (formerly E0008 procedure.md)

### Configuration

- Model: Qwen3.8-27B, GPTQ 4-bit checkpoint (directory `Qwen3.8-27B-GPTQ-4bit`), served under the name `local-qwen-3.8-27b`; weights cast from bfloat16 to float16 at load.
- Engine: vLLM 0.31.0+rdna in the container image `docker.io/blivioniag/vllm-rdna:v0.31.0-extras` (digest `sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127`), attention backend `RDNA_ATTN`, GPTQ kernel `RDNA2W4A16LinearKernel`.
- Hardware: two AMD Radeon Pro V620 (gfx1030). The model is split with tensor parallelism 2 over both GPUs; all-reduce goes through NCCL (`VLLM_RDNA_AR=0`) because the GPUs report no peer access.
- Speculative decoding: none (no `--speculative-config`). The configuration with MTP is the section above.
- KV cache: fp16 (`--kv-cache-dtype auto`). `int8` is not accepted by 0.31 and `fp8` is rejected by `RDNA_ATTN`.
- SDMA: `HSA_ENABLE_SDMA=0` in the container environment.
- Slots and context: `--max-num-seqs 4`, `--max-model-len 131072` shared by all sequences (a pool of 497,922 KV tokens), `--max-num-batched-tokens 8192`, chunked prefill and prefix caching on. There is no fixed context per slot, so a slots-and-context comparison with the llama.cpp entries does not apply as stated.

### Launch

Launcher: `runs/2026-11-08-tp2-no-mtp/artifacts/start_vllm.sh` (parameterised copy; `--dry-run` prints the command). Variables select the model directory, the cache directory, the port, the draft count (`MTP=0` here) and the KV dtype (`KVD=auto`). The server arguments as run, recorded by the client wrapper, are in `runs/2026-11-08-tp2-no-mtp/artifacts/launch-args-as-run.json`:

```
MTP=0 KVD=auto RUN_DIR=$RUN_DIR MODEL_DIR=$MODEL_DIR STATE_DIR=$STATE_DIR CONTAINER_HF_CACHE=$CONTAINER_HF_CACHE ./start_vllm.sh

vllm serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 \
  --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq \
  --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype auto \
  --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching \
  --enable-prompt-tokens-details --language-model-only --skip-mm-profiling \
  --compilation-config '{"mode":3,"cudagraph_mode":"FULL_DECODE_ONLY"}'
```

- Two environment settings were required for the container to start under the image on this hardware: `LD_PRELOAD` of the system `libamd_smi` (otherwise `torch.cuda.device_count()` returns 0) and `VLLM_RDNA_AR=0` (otherwise the peer-access call in the custom all-reduce fails and a later torch call fails with `invalid device ordinal`; whether the first failure causes the second was not tested). Both are described in [entry 0001](../0001-vllm-rdna-zero-gpus/README.md).
- Cells are issued by the benchmark client against `http://localhost:8300` with `--vllm --no-think --tokens-per-char 0.27` (`runs/2026-11-08-tp2-no-mtp/artifacts/bench-commands.txt`).

### Deviations from the cell definitions in method/README.md

- Prompts are sized by a characters-per-token ratio, not with the server's tokenizer; the resulting counts are reported (11402 to 11412 server-counted prompt tokens).
- The warm four-stream cell has one measured run instead of three measured seeds; its priming stream shared the call with a first run.
- Only `single12k_cold` and `x4_warm` were run. `single12k_warm`, `x4_cold`, `aider_polyglot_subset60` and `opencode_probes` were not run.
- Start-to-start gap: the previous server start was 04:12:01Z and this one 04:32:21Z, 1220 s. The thermal guard was run before each cell by the wrapper; its script and thresholds are not in the repository, and the smallest margin reported is in `runs/2026-11-08-tp2-no-mtp/artifacts/report-excerpts.txt`.
