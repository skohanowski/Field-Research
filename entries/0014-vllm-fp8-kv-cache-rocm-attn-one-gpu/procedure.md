# Procedure

Commands as run on 2026-11-19 and 2026-11-20, with local paths replaced by variables and the numeric IPv4 loopback address written as `localhost` (`$VLLM_MODEL_DIR`, `$VLLM_STATE`, `$CONTAINER_HOME`, `$RESULTS_NIGHT3`). One sequencer script started the five runs in a fixed order, each with a fresh server, the 900 s minimum start-to-start gap, a per-run time cap (30 min for R1 and R2, 70 min for R3 to R5) and a thermal and memory guard; a failed run never stopped the sequence and nothing was retried. `bench_conc.py`, the prompt corpus and the guard scripts are not published; the new temperature-0 client and the configuration proof are (`artifacts/harness/`).

## Launch (all five runs)

Plain `docker run`, no `sudo`, one card (`ROCR_VISIBLE_DEVICES=1`, `HIP_VISIBLE_DEVICES=0`). The line below is `artifacts/docker_cmd.txt` of r2-fp8-len12800; the other four differ from it as follows (token diffs of the five files): r1-kv16-len12800 has `--kv-cache-dtype auto`; r3-fp8-len48000 has `--max-model-len 48000`; r4-fp8-len49152 has `--max-model-len 49152`; r5-fp8-len49152-nomtp has `--max-model-len 49152` and no `--speculative-config`. Against last night's launches (entries 0012 and 0013) the line has `-e VLLM_USE_RDNA2_FA=0` in place of `=1` and no `--attention-backend RDNA_ATTN`.

```
docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g --device /dev/kfd --device /dev/dri --group-add 992 --group-add 44 --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no -v $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit:/model:ro -v $VLLM_STATE/hf:$CONTAINER_HOME/.cache/huggingface -v $VLLM_STATE/compile-cache:/compile-cache -v $VLLM_STATE/triton-cache:/triton-cache -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0 -e HIP_VISIBLE_DEVICES=0 -e ROCR_VISIBLE_DEVICES=1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0 -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0 -e VLLM_USE_RDNA2_FA=0 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1 -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64 -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0 -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8 -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10 docker.io/blivioniag/vllm-rdna:v0.31.0-extras serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 --tensor-parallel-size 1 --dtype float16 --quantization gptq --max-model-len 12800 --gpu-memory-utilization 0.92 --kv-cache-dtype fp8 --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching --enable-prompt-tokens-details --language-model-only --skip-mm-profiling --compilation-config \{\"mode\":3\,\"cudagraph_mode\":\"FULL_DECODE_ONLY\"\} --speculative-config \{\"method\":\"mtp\"\,\"num_speculative_tokens\":2\} 
```

The configuration was proven from the server log after the boot and again at the end of each run (`artifacts/harness/assert_run.py`, results in `artifacts/config_assert_boot.txt` and `artifacts/config_assert.txt`): the engine line must show the intended `kv_cache_dtype` and `max_seq_len`, every attention-backend selection line must name ROCM_ATTN, and there must be no `--attention-backend` flag, no pin line and no refusal.

## Client calls (only after a healthy start; R5 only, because R1 to R4 never became healthy)

Warm-up: one 16-token request. Then, per seed in the foreground under a timeout (580 s; 1500 s for the interference cell):

```
bench_conc.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
sample_client.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --max-tokens 300 --no-think --seed 0
bench_conc.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}
```

The exact calls are in `artifacts/cells/*/bench_cmds.txt` of r5-fp8-len49152-nomtp. The third call ran for seed 0 only and was killed at the 1500 s bound.

## Recompute the figures

From the root of this repository, against the published files:

```
python3 -I entries/0014-vllm-fp8-kv-cache-rocm-attn-one-gpu/artifacts/analysis/analyze.py entries/0014-vllm-fp8-kv-cache-rocm-attn-one-gpu entries/0013-agent-chains-vllm-prefill-budget-and-fit
```
