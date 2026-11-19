# Procedure

Commands as run on 2026-11-19, with local paths replaced by variables and the numeric IPv4 loopback address written as `localhost` throughout (`$MODEL_DIR`, `$LLAMA_HIP_SRC`, `$VLLM_MODEL_DIR`, `$VLLM_STATE`, `$CONTAINER_HOME`, `$RESULTS_NIGHT2`). Each configuration got a fresh server and, where it became healthy, one 16-token warm-up request and then its cells; the server was stopped at the end and the next run waited for a 900 s minimum start-to-start gap. `bench_conc.py`, the prompt corpus and the thermal and guard scripts are not published; the chain client is (`artifacts/harness/chain_client.py`).

## ch-b2048 and ch-b512

Launch (`artifacts/cmdline.txt` of each run), environment `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=1`; the two runs differ in `-b` only (2048 and 512; `-ub` is 512 in both):

```
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 2048 -ub 512 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Client call, once per seed in the foreground under a 1800 s bound (`artifacts/cells/agentic_chains/` of each run):

```
chain_client.py --model local-qwen-27b --chains 4 --turns 12 --compactions 1 --large-results 1 --no-think --seed {0,1}
```

## kvf16-b2048

The launch of ch-b2048 with `-ctk f16 -ctv f16` in place of `-ctk q8_0 -ctv q8_0` (`artifacts/cmdline.txt`). The server died during load; no client call was made. Planned after a healthy start: the warm-up and the four cells of entry 0012 (`single12k_cold`, `single12k_warm`, `x4_warm`, `interference_2x40k`).

## vllm-tp2-mnbt8192 and vllm-tp2-mnbt2048

Launch (`artifacts/docker_cmd.txt` of each run; tensor parallel 2, both cards); the two runs differ in `--max-num-batched-tokens` only (8192 and 2048). Plain `docker run`, no `sudo`.

```
docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g --device /dev/kfd --device /dev/dri --group-add 992 --group-add 44 --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no -v $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit:/model:ro -v $VLLM_STATE/hf:$CONTAINER_HOME/.cache/huggingface -v $VLLM_STATE/compile-cache:/compile-cache -v $VLLM_STATE/triton-cache:/triton-cache -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0 -e HIP_VISIBLE_DEVICES=0\,1 -e ROCR_VISIBLE_DEVICES=0\,1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0 -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0 -e VLLM_USE_RDNA2_FA=1 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1 -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64 -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0 -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8 -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10 docker.io/blivioniag/vllm-rdna:v0.31.0-extras serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype auto --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching --enable-prompt-tokens-details --language-model-only --skip-mm-profiling --compilation-config \{\"mode\":3\,\"cudagraph_mode\":\"FULL_DECODE_ONLY\"\} --speculative-config \{\"method\":\"mtp\"\,\"num_speculative_tokens\":2\}
```

Client call, per seed (`--vllm` selects the vLLM request form; prompts are sized at 0.27 tokens per character, the server counted 37482 to 37489 tokens):

```
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}
```

## vllm-tp1-len12800, vllm-tp1-len49152-mnbt2048, vllm-tp1-len49152-nomtp

One card (`ROCR_VISIBLE_DEVICES=1 HIP_VISIBLE_DEVICES=0`, tensor parallel 1). The three launches differ from the failed `vllm-tp1-ctx49152` launch of [entry 0012](../0012-llama-cpp-batch-size-neighbour-stall/) (`--max-model-len 49152 --max-num-batched-tokens 8192`, MTP 2) as follows: vllm-tp1-len12800 has `--max-model-len 12800` (one change, from vllm-tp1 and from vllm-tp1-ctx49152 alike, which differ from each other in that value only), vllm-tp1-len49152-mnbt2048 has `--max-num-batched-tokens 2048`, vllm-tp1-len49152-nomtp has no `--speculative-config` (`artifacts/docker_cmd.txt` of each run). Client call, only if healthy, per seed:

```
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
```

Recompute the figures from the published rows:

```
python3 -I artifacts/analysis/analyze.py runs/2026-11-19-ch-b512/artifacts/cells/agentic_chains/bench.jsonl
python3 -I artifacts/analysis/analyze.py runs/2026-11-19-vllm-tp2-mnbt2048/artifacts/cells/interference_2x40k/bench.jsonl --vllm
```

