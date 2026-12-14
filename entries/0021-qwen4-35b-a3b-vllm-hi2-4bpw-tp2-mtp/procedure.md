# Procedure

One configuration, `hi2-tp2-mtp2`. Everything here describes what the operator's harness did on 2026-12-08; the harness scripts and the benchmark client (`bench_conc.py`) are not in this repository, so this is a description, not a runnable script. `$MODEL_DIR` is the HI2 checkpoint directory, `$STATE` a directory for caches, `$OUT` the run's output directory, `$PORT` 8401.

## Preconditions
- The production Flash-Next service was stopped by the harness before the launch and restored afterwards (its outcome is outside this entry). No other GPU process was running; sysfs showed 16 MiB of VRAM in use on each card (`artifacts/run_notes.md`); that no other GPU process was running is inferred from that.
- GPU performance level was left as found (`auto`). ECC off, kernel as in [environment.md](runs/2026-12-08-vllm-hi2-tp2/environment.md).

## Server launch
The full line is [artifacts/docker_cmd.txt](runs/2026-12-08-vllm-hi2-tp2/artifacts/docker_cmd.txt). Its shape, with the fork image pinned by digest:

```
docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g \
  --device /dev/kfd --device /dev/dri --ulimit memlock=-1 --restart=no \
  -v $MODEL_DIR:/model:ro -v $STATE/hf:<container-home>/.cache/huggingface \
  -v $STATE/compile-cache:/compile-cache -v $STATE/triton-cache:/triton-cache \
  -e HIP_VISIBLE_DEVICES=0,1 -e ROCR_VISIBLE_DEVICES=0,1 -e VLLM_RDNA_AR=0 -e HSA_ENABLE_SDMA=0 \
  -e GPU_MAX_HW_QUEUES=4 -e OMP_NUM_THREADS=4 ...(recipe environment, see docker_cmd.txt) \
  --entrypoint python <image>@sha256:2fad6139...d8012 -m vllm.entrypoints.openai.api_server \
  --model /model --served-model-name qwen4-35b-hi2 --host localhost --port $PORT \
  --attention-backend RDNA_ATTN --tensor-parallel-size 2 --enable-expert-parallel --dtype float16 \
  --block-size 2048 --max-model-len 65536 --gpu-memory-utilization 0.92 --kv-cache-dtype auto \
  --max-num-seqs 8 --max-num-batched-tokens 4096 --enable-prefix-caching --mamba-cache-mode align \
  --enable-prompt-tokens-details --tokenizer /model/tokenizer-compat \
  --speculative-config '{"method":"mtp","num_speculative_tokens":2,"use_local_argmax_reduction":true}' \
  (plus a compilation config, vision limits and a tuned-MoE config folder; see docker_cmd.txt)
```

`VLLM_RDNA_AR=0` is the setting that entries 0001 and 0005 needed; HIP reported no peer access between the cards in their probes, and how that leads to the failure was not resolved. The harness polled until healthy (285 s); the endpoint is not recorded here.

## Cells
One `bench_conc.py` call per seed, in the foreground, with `--url http://localhost:$PORT --vllm --model qwen4-35b-hi2 --tokens-per-char 0.27 --prompt-tokens 12000 --no-think`:
- `single12k_cold`: `--conc 1 --runs 1 --max-tokens 600 --cold`, seeds 0 to 2.
- `single12k_warm`: same with `--warm`, seeds 0 to 3 (seed 0 primes the cache).
- `x4_cold`: `--conc 4 --runs 1 --max-tokens 400 --cold`, seeds 0 to 2.
- `x4_warm`: same with `--warm`, seeds 0 to 3 (seed 0 primes).
The exact commands are in `artifacts/cells/*.cmds.txt`. A 16-token warm-up request preceded the cells.

## Aider
The exact command, as the harness recorded it, is [artifacts/aider/command.txt](runs/2026-12-08-vllm-hi2-tp2/artifacts/aider/command.txt) (host paths replaced by placeholders). The block below is a readable shape of it, not a copy; it omits `--cidfile`, `-e AIDER_DOCKER=1`, `-e AIDER_BENCHMARK_DIR` and the trailing `--stats` step.
```
docker run --rm --network host --memory=12g --memory-swap=12g \
  -e OPENAI_API_BASE=http://localhost:$PORT/v1 -e OPENAI_API_KEY=local \
  -v $SUBSET60:/benchmarks/polyglot-subset60:ro \
  -v $SETTINGS:/cfg/model-settings.yml:ro -v $OUT/aider:/results aider-benchmark \
  bash -c "cd /aider && ./benchmark/benchmark.py /results/run --model openai/qwen4-35b-hi2 \
    --edit-format whole --tries 2 --threads 4 --exercises-dir polyglot-subset60 \
    --read-model-settings /cfg/model-settings.yml --new"
```
`$SETTINGS` is [artifacts/model-settings.yml](runs/2026-12-08-vllm-hi2-tp2/artifacts/model-settings.yml): whole-file edit format, no repository map, temperature 0, no streaming, and `extra_params.extra_body.chat_template_kwargs.enable_thinking: false`. Cap 10,800 s (not reached).

## Derived figures
- `python3 -I columns.py <run dir>` (the harness's six-column script) prints the medians in `artifacts/columns-output.txt`: decode and first token over all cold rows; warm first token over seeds 1 to 3 rows whose `cached_tokens` is above 0; the aggregate as the median over seeds of the call's aggregate; the mean warm multi-stream first token as the median over seeds of each seed's mean over its four streams.
- Per-call means (0.9714, 0.9608, 0.9509 s), the pooled median (1.14 s), cache counts and the per-language aider counts were computed from `artifacts/cells/x4_warm.jsonl` and `artifacts/aider/exercise-results.tsv` for this entry.
