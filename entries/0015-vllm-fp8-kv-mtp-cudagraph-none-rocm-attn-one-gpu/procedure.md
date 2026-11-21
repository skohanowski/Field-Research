# Procedure

Commands as run on 2026-11-21, with local paths replaced by variables and the numeric IPv4 loopback address written as `localhost` (`$VLLM_MODEL_DIR`, `$VLLM_STATE`, `$CONTAINER_HOME`, `$RESULTS_RETRY`, `$BENCH_DIR`, `$CORE_DIR`, `$TMPDIR`). One sequencer script started the six runs in a fixed order, each with a fresh server, the 900 s minimum start-to-start gap, a per-run time cap (30 to 60 min) and a thermal and memory guard; a failed run never stopped the sequence and nothing was retried. The sequencer is not published; its plan, its summary and its console log are (`artifacts/report/`). `bench_conc.py`, the prompt corpus and the guard scripts are not published; the configuration proof, the temperature-0 client and the summary script are (`artifacts/harness/`).

## Recipe rule (N5 and N6)

The sequencer chose the graph setting of N5 and N6 right before each started, from the earlier runs' own `status.txt` and `cells_summary.txt` (`artifacts/report/PLAN.md` section 3; decisions in `artifacts/report/recipe_decisions.txt`): N5 used `GPU_MAX_HW_QUEUES=1` if N3 worked, else `cudagraph_mode` NONE if N1 worked; N6 used N5's recipe if N5 worked, else TRITON_ATTN if N4 worked. "Worked" meant status `ok` or `partial` and the cells `single12k_cold` and `batch4_cold` both finished with rc=0. N3 was `failed`, N1 `ok`, so N5 and N6 ran with `cudagraph_mode` NONE.

## Launch (all six runs)

Plain `docker run`, no `sudo`, one card (`ROCR_VISIBLE_DEVICES=1`, `HIP_VISIBLE_DEVICES=0`). The line below is `artifacts/docker_cmd.txt` of n1-kv16-len12800-cgnone; the other five differ from it as follows (token diffs, `artifacts/analysis/analysis_output.txt`): n2-kv16-len49152-nomtp has `--max-model-len 49152`, `"cudagraph_mode":"FULL_DECODE_ONLY"` and no `--speculative-config`; n3-kv16-len12800-hwq1 has `GPU_MAX_HW_QUEUES=1` and `FULL_DECODE_ONLY`; n4-fp8-len12800-tritonattn has `--attention-backend TRITON_ATTN` after `--port 8300`, `--kv-cache-dtype fp8` and `FULL_DECODE_ONLY`; n5-fp8-len12800-rocm has `--kv-cache-dtype fp8`; n6-fp8-len48000-best has `--kv-cache-dtype fp8` and `--max-model-len 48000`.

```
docker run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g --device /dev/kfd --device /dev/dri --group-add 992 --group-add 44 --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no -v $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit:/model:ro -v $VLLM_STATE/hf:$CONTAINER_HOME/.cache/huggingface -v $VLLM_STATE/compile-cache:/compile-cache -v $VLLM_STATE/triton-cache:/triton-cache -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0 -e HIP_VISIBLE_DEVICES=0 -e ROCR_VISIBLE_DEVICES=1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0 -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0 -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0 -e VLLM_USE_RDNA2_FA=0 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1 -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64 -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0 -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8 -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10 docker.io/blivioniag/vllm-rdna:v0.31.0-extras serve /model --served-model-name local-qwen-3.8-27b --host localhost --port 8300 --tensor-parallel-size 1 --dtype float16 --quantization gptq --max-model-len 12800 --gpu-memory-utilization 0.92 --kv-cache-dtype auto --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching --enable-prompt-tokens-details --language-model-only --skip-mm-profiling --compilation-config \{\"mode\":3\,\"cudagraph_mode\":\"NONE\"\} --speculative-config \{\"method\":\"mtp\"\,\"num_speculative_tokens\":2\}
```

The configuration was proven from the server log after the boot and again at the end of each run (`artifacts/harness/assert_run.py`, results in `artifacts/config_assert_boot.txt` and `artifacts/config_assert.txt`): the engine line must show the intended `kv_cache_dtype`, `max_seq_len` and `cudagraph_mode`, every attention-backend selection line must name the intended backend, the container environment must hold the intended `GPU_MAX_HW_QUEUES`, graph capture lines must match the graph mode, and, for the runs with MTP, a 10 s statistics interval must show four requests running and decoding together with all four client streams emitting through it.

## Client calls (only after a healthy start)

Warm-up: one 16-token request. Then, per call in the foreground with a thermal guard before every call and a watchdog that stops a cell that makes no progress for 300 s (900 s for the 40k cell; `artifacts/report/PLAN.md` section 4):

```
bench_conc.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think --cold --seed {0,1,2}
sample_client.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --max-tokens 300 --no-think --seed 0
bench_conc.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 2000 --conc 4 --runs 1 --max-tokens 600 --no-think --cold --seed 0
bench_conc.py --url http://localhost:8300 --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27 --prompt-tokens 40000 --conc 1 --runs 1 --max-tokens 300 --no-think --cold --seed 0
```

The third call (`batch4_cold`) ran in every MTP run and the fourth (`single40k_cold`) in N6 only. The exact calls are in `artifacts/cells/*/bench_cmds.txt` of each run.

## Recompute the figures

From the root of this repository, against the published files:

```
python3 -I entries/0015-vllm-fp8-kv-mtp-cudagraph-none-rocm-attn-one-gpu/artifacts/analysis/analyze.py entries/0015-vllm-fp8-kv-mtp-cudagraph-none-rocm-attn-one-gpu entries
```
