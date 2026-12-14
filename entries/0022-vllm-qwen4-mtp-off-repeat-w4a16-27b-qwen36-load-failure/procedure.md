# Procedure

Five configurations, each one launch. Everything here describes what the operator's harness did on 2026-12-10; the harness scripts and the benchmark client (`bench_conc.py`) are not in this repository, so this is a description, not a runnable script. `$MODEL_DIR` is the checkpoint directory of the arm, `$STATE` a directory for caches, `$PORT` 8401.

## Preconditions
- The production Flash-Next service was stopped by the harness before the first arm of each folder and restored afterwards (its outcome is outside this entry). One container named `vllm-v031` at a time; each arm's container was removed and confirmed gone before the next. No other GPU process was running; sysfs showed 16 MiB of VRAM in use on each card before each launch (`artifacts/sampler.log`).
- GPU performance level left as found (`auto`). ECC off, kernel and image as in each run's `environment.md`.

## Server launch
The full line of each arm is its `artifacts/docker_cmd.txt`. The Qwen4 arms share one shape (as [0021](../0021-qwen4-35b-a3b-vllm-hi2-4bpw-tp2-mtp/procedure.md)), with the fork image pinned by digest `sha256:2fad6139...d8012`:

```
docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g \
  --device /dev/kfd --device /dev/dri --ulimit memlock=-1 --restart=no \
  -v $MODEL_DIR:/model:ro -v $STATE/...caches... (recipe environment, see docker_cmd.txt) \
  --entrypoint python <image>@sha256:2fad6139...d8012 -m vllm.entrypoints.openai.api_server \
  --model /model --served-model-name <alias> --host localhost --port $PORT \
  --attention-backend RDNA_ATTN --tensor-parallel-size 2 --enable-expert-parallel --dtype float16 \
  --block-size 2048 --max-model-len 65536 --gpu-memory-utilization 0.92 --kv-cache-dtype auto \
  --max-num-seqs 8 --max-num-batched-tokens 4096 --enable-prefix-caching --mamba-cache-mode align \
  --enable-prompt-tokens-details --tokenizer /model/tokenizer-compat \
  --speculative-config '{"method":"mtp","num_speculative_tokens":2,"use_local_argmax_reduction":true}' \
  (plus a compilation config, vision limits and a tuned-MoE config folder; see docker_cmd.txt)
```

Differences between arms, read from the `docker_cmd.txt` files:
- `hi2v5-mtp2-repeat`: as above with the HI2 v5 checkpoint; the same line as 0021's.
- `hi2v5-mtp-off`: the `--speculative-config` argument removed and `cudagraph_capture_sizes` `[1,2,4,8]` in the compilation config (`[3,6,12,24]` in the others).
- `qwen4-w4a16`: `$MODEL_DIR` is the W4A16 checkpoint and the served name `qwen4-35b-w4a16`; nothing else differs from the repeat arm's line. There is no `--quantization` flag; the checkpoint's `quantization_config` is read by the engine.
- `27b-gptq-mtp2`: `--quantization gptq --max-model-len 131072 --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --language-model-only --skip-mm-profiling`, a compilation config with `FULL_DECODE_ONLY`, MTP 2 without `use_local_argmax_reduction`, no `--enable-expert-parallel`, no `--block-size`, no `--tokenizer`.
- `qwen36-awq-mtp2`: `--block-size 1024 --gpu-memory-utilization 0.90 --max-num-batched-tokens 2048 --language-model-only`, expert parallel, MTP 2 with `use_local_argmax_reduction`, no `--quantization` flag.

`VLLM_RDNA_AR=0` is set in the environment as in 0021. `/v1/models` was polled until healthy; for the failed arm the poll ended with exit 1 and a watchdog recorded the server as dead.

## Cells
One `bench_conc.py` call per seed, in the foreground, with `--url http://localhost:$PORT --vllm --model <alias> --tokens-per-char 0.27 --prompt-tokens 12000 --no-think`:
- `single12k_cold`: `--conc 1 --runs 1 --max-tokens 600 --cold`, seeds 0 to 2.
- `single12k_warm`: same with `--warm`, seeds 0 to 3 (seed 0 primes the cache).
- `x4_cold`: `--conc 4 --runs 1 --max-tokens 400 --cold`, seeds 0 to 2.
- `x4_warm`: same with `--warm`, seeds 0 to 3 (seed 0 primes).
The exact commands are in each run's `artifacts/cells/*.cmds.txt`. A 16-token warm-up request preceded the cells. No aider step was run.

## Derived figures
- `python3 -I columns.py <run dir>` (the harness's six-column script) prints the medians in each `artifacts/columns-output.txt`: decode and first token over all cold rows; warm first token over seeds 1 to 3 rows whose `cached_tokens` is above 0; the aggregate as the median over seeds of the call's aggregate; the mean warm multi-stream first token as the median over seeds of each seed's mean over its four streams.
- The `results.jsonl` ranges, per-call means, pooled medians and MTP sums were computed from `artifacts/cells/*.jsonl` and `artifacts/server-excerpts.txt` for this entry. The MTP window is the SpecDecoding log lines between the first cell start and the last cell end.
