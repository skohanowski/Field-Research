# Procedure

Commands as run on 2026-11-17, with local paths replaced by variables and the numeric IPv4 loopback address written as `localhost` throughout, including the `--host` argument below (`$MODEL_DIR`, `$LLAMA_VK_SRC`, `$LLAMA_HIP_SRC`, `$RESULTS`, `$BENCH_CONC`); the harness scripts are in `artifacts/harness/` and are not runnable as published. Each configuration got a fresh server, one 16-token warm-up request, then the cells below in this order, the server was stopped at the end, and the next run waited for a 900 s minimum start-to-start gap. The prompt corpus and `bench_conc.py` are not published.

## vulkan-1gpu

Launch (`artifacts/cmdline.txt`), with the environment `LD_LIBRARY_PATH=$LLAMA_VK_SRC/build/bin GGML_VK_VISIBLE_DEVICES=1`:

```
$LLAMA_VK_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b-vulkan-1gpu -dev Vulkan0 -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Client calls, one per seed, in the foreground under `timeout 580` (first call of each cell shown; the seeds are listed):

```
# single12k_cold
bench_conc.py --model local-qwen-27b-vulkan-1gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
# single12k_warm
bench_conc.py --model local-qwen-27b-vulkan-1gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# single12k_exact_repeat
bench_conc.py --model local-qwen-27b-vulkan-1gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed 3
# x4_cold
bench_conc.py --model local-qwen-27b-vulkan-1gpu --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold --seed {0,1,2}
# x4_warm
bench_conc.py --model local-qwen-27b-vulkan-1gpu --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# interference_2x40k
bench_conc.py --model local-qwen-27b-vulkan-1gpu --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}
```

Recompute the figures from the published rows:

```
python3 -I runs/2026-11-17-vulkan-1gpu/artifacts/analyze.py runs/2026-11-17-vulkan-1gpu/artifacts
```

## vulkan-2gpu

Launch (`artifacts/cmdline.txt`), with the environment `LD_LIBRARY_PATH=$LLAMA_VK_SRC/build/bin GGML_VK_VISIBLE_DEVICES=0,1`:

```
$LLAMA_VK_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b-vulkan-2gpu -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 -fit off --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Client calls, one per seed, in the foreground under `timeout 580` (first call of each cell shown; the seeds are listed):

```
# single12k_cold
bench_conc.py --model local-qwen-27b-vulkan-2gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
# single12k_warm
bench_conc.py --model local-qwen-27b-vulkan-2gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# single12k_exact_repeat
bench_conc.py --model local-qwen-27b-vulkan-2gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed 3
# x4_cold
bench_conc.py --model local-qwen-27b-vulkan-2gpu --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold --seed {0,1,2}
# x4_warm
bench_conc.py --model local-qwen-27b-vulkan-2gpu --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# interference_2x40k
bench_conc.py --model local-qwen-27b-vulkan-2gpu --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}
```

Recompute the figures from the published rows:

```
python3 -I runs/2026-11-17-vulkan-2gpu/artifacts/analyze.py runs/2026-11-17-vulkan-2gpu/artifacts
```

## hip-1gpu

Launch (`artifacts/cmdline.txt`), with the environment `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=1`:

```
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Client calls, one per seed, in the foreground under `timeout 580` (first call of each cell shown; the seeds are listed):

```
# single12k_cold
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
# single12k_warm
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# single12k_exact_repeat
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed 3
# x4_cold
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold --seed {0,1,2}
# x4_warm
bench_conc.py --model local-qwen-27b --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# interference_2x40k
bench_conc.py --model local-qwen-27b --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}
```

Recompute the figures from the published rows:

```
python3 -I runs/2026-11-17-hip-1gpu/artifacts/analyze.py runs/2026-11-17-hip-1gpu/artifacts
```

## hip-2gpu

Launch (`artifacts/cmdline.txt`), with the environment `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0`:

```
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b-2gpu -ngl 99 --split-mode layer --tensor-split 1,1 -fit off --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Client calls, one per seed, in the foreground under `timeout 580` (first call of each cell shown; the seeds are listed):

```
# single12k_cold
bench_conc.py --model local-qwen-27b-2gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
# single12k_warm
bench_conc.py --model local-qwen-27b-2gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# single12k_exact_repeat
bench_conc.py --model local-qwen-27b-2gpu --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed 3
# x4_cold
bench_conc.py --model local-qwen-27b-2gpu --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold --seed {0,1,2}
# x4_warm
bench_conc.py --model local-qwen-27b-2gpu --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
```

Recompute the figures from the published rows:

```
python3 -I runs/2026-11-17-hip-2gpu/artifacts/analyze.py runs/2026-11-17-hip-2gpu/artifacts
```

## vllm-tp2-reference

Launch (`artifacts/docker_cmd.txt`):

```
sudo -n docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g --device /dev/kfd --device /dev/dri --group-add 992 --group-add 44 --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no -v $MODEL_DIR_VLLM:/model:ro -v $VLLM_STATE/hf:$CONTAINER_HOME/.cache/huggingface -v $VLLM_STATE/compile-cache:/compile-cache -v $VLLM_STATE/triton-cache:/triton-cache -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0 -e HIP_VISIBLE_DEVICES=0\,1 -e ROCR_VISIBLE_DEVICES=0\,1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0 -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0 -e VLLM_USE_RDNA2_FA=1 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1 -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64 -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0 -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8 -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10 docker.io/blivioniag/vllm-rdna:v0.31.0-extras serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype auto --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching --enable-prompt-tokens-details --language-model-only --skip-mm-profiling --compilation-config \{\"mode\":3\,\"cudagraph_mode\":\"FULL_DECODE_ONLY\"\} --speculative-config \{\"method\":\"mtp\"\,\"num_speculative_tokens\":2\}
```

Client calls, one per seed, in the foreground under `timeout 580` (first call of each cell shown; the seeds are listed):

```
# single12k_cold
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
# single12k_warm
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
# single12k_exact_repeat
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --warm --seed 3
# x4_cold
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold --seed {0,1,2}
# x4_warm
bench_conc.py --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --warm --seed {0,1,2,3} (seed 0 primer excluded)
```

Recompute the figures from the published rows:

```
python3 -I runs/2026-11-17-vllm-tp2-reference/artifacts/analyze.py runs/2026-11-17-vllm-tp2-reference/artifacts
```
