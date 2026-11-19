# Procedure

Commands as run on 2026-11-18 and 2026-11-19, with local paths replaced by variables and the numeric IPv4 loopback address written as `localhost` throughout (`$MODEL_DIR`, `$LLAMA_HIP_SRC`, `$VLLM_MODEL_DIR`, `$VLLM_STATE`, `$CONTAINER_HOME`, `$RESULTS_NIGHT1`); the harness's per-run files are in each run's `artifacts/` and its summary script is `artifacts/harness/summarize.py`, none of the harness is runnable as published. Each configuration got a fresh server, one 16-token warm-up request, then the cells below in this order; the server was stopped at the end, and the next run waited for a 900 s minimum start-to-start gap. The prompt corpus and `bench_conc.py` are not published; the rows carry `prompt_sha256`.

## a-b2048, a-b512, a-b256, a-b128

Launch (`artifacts/cmdline.txt` of each run), with the environment `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=1`. The four runs differ in the `-b` and `-ub` tokens only: `-b 2048 -ub 512` (a-b2048), `-b 512 -ub 512`, `-b 256 -ub 256`, `-b 128 -ub 128`.

```
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 2048 -ub 512 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Client calls, one per seed, in the foreground (the first call of each cell shown; the seeds are listed; the interference call has a 1500 s bound, the others 580 s):

```
# single12k_cold
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
# single12k_warm
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# x4_warm
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# interference_2x40k
bench_conc.py --model local-qwen-27b --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}
```

Recompute the figures from the published rows (the cell name is read from the folder name):

```
python3 -I artifacts/analysis/analyze.py runs/2026-11-18-a-b512/artifacts/cells/interference_2x40k/bench.jsonl
```

## vllm-tp1 and vllm-tp1-ctx49152

Launch (`artifacts/docker_cmd.txt` of each run); the two runs differ in `--max-model-len` only (131072 and 49152). Plain `docker run`, no `sudo`.

```
docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g --device /dev/kfd --device /dev/dri --group-add 992 --group-add 44 --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no -v $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit:/model:ro -v $VLLM_STATE/hf:$CONTAINER_HOME/.cache/huggingface -v $VLLM_STATE/compile-cache:/compile-cache -v $VLLM_STATE/triton-cache:/triton-cache -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0 -e HIP_VISIBLE_DEVICES=0 -e ROCR_VISIBLE_DEVICES=1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0 -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0 -e VLLM_USE_RDNA2_FA=1 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1 -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64 -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0 -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8 -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10 docker.io/blivioniag/vllm-rdna:v0.31.0-extras serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 --attention-backend RDNA_ATTN --tensor-parallel-size 1 --dtype float16 --quantization gptq --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype auto --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching --enable-prompt-tokens-details --language-model-only --skip-mm-profiling --compilation-config \{\"mode\":3\,\"cudagraph_mode\":\"FULL_DECODE_ONLY\"\} --speculative-config \{\"method\":\"mtp\"\,\"num_speculative_tokens\":2\}
```

No client call was made in either run: the engine stopped at start (`artifacts/server.log`). The cells planned after a healthy start were the warm-up, `single12k_cold`, `single12k_warm`, `single12k_exact_repeat`, `x4_cold`, `x4_warm` and `interference_2x40k`, with `--vllm --tokens-per-char 0.27` as in the two-GPU vLLM reference of entry 0010.

