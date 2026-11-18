#!/usr/bin/env bash
# Start the vLLM container for this exploration: Qwen3.8-27B GPTQ 4-bit, tensor parallel 2 over both GPUs,
# no speculative decoding (MTP=0), fp16 KV cache (KVD=auto).
# Parameterised copy of the launcher used in the run (not the as-run script). The launch arguments as run are in
# launch-args-as-run.json and the environment differences from the unmodified launcher in launch-diff-as-run.txt.
#
#   MTP=0 KVD=auto MODEL_DIR=<models>/Qwen3.8-27B-GPTQ-4bit STATE_DIR=<state>/vllm-state ./start_vllm.sh [--dry-run]
#
# Variables (defaults in brackets):
#   IMG        container image   [docker.io/blivioniag/vllm-rdna:v0.31.0-extras]
#   MODEL_DIR  host directory of the GPTQ model, mounted read-only at /model   [required]
#   STATE_DIR  host directory for the Hugging Face, compile and Triton caches  [required]
#   PORT       listen port       [8300]
#   MTP        0 = no speculative decoding, N > 0 = MTP with N draft tokens   [0]
#   KVD        --kv-cache-dtype  [auto]  (int8 is not a valid value in 0.31; fp8 is rejected by RDNA_ATTN)
#   RUN_DIR    where image_digest.txt is appended   [$PWD]
#   DOCKER     docker command    [docker]  (the run used it through sudo)
#   AMDSMI_PRELOAD  libamd_smi to preload inside the container   [/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0]
# --dry-run prints the docker command and exits; nothing is started. Without it the script starts a GPU workload.
set -euo pipefail
IMG=${IMG:-docker.io/blivioniag/vllm-rdna:v0.31.0-extras}
: "${MODEL_DIR:?set MODEL_DIR}"; : "${STATE_DIR:?set STATE_DIR}"
CONTAINER_HF_CACHE=${CONTAINER_HF_CACHE:?path of the Hugging Face cache inside the container (the as-run value was the default cache directory of the container user)}
PORT=${PORT:-8300}; MTP=${MTP:-0}; KVD=${KVD:-auto}; RUN_DIR=${RUN_DIR:-$PWD}
DOCKER=${DOCKER:-docker}
AMDSMI_PRELOAD=${AMDSMI_PRELOAD:-/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0}
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1

if [ "$MTP" != "0" ]; then SPEC=(--speculative-config "{\"method\":\"mtp\",\"num_speculative_tokens\":$MTP}"); else SPEC=(); fi

CMD=($DOCKER run -d --name vllm-v031 --network=host --ipc=host --shm-size 16g
  --device /dev/kfd --device /dev/dri --group-add "$(getent group render | cut -d: -f3)" --group-add "$(getent group video | cut -d: -f3)"
  --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no
  -v "$MODEL_DIR":/model:ro -v "$STATE_DIR"/hf:"$CONTAINER_HF_CACHE" -v "$STATE_DIR"/compile-cache:/compile-cache -v "$STATE_DIR"/triton-cache:/triton-cache
  -e LD_PRELOAD="$AMDSMI_PRELOAD" -e HIP_VISIBLE_DEVICES=0,1 -e ROCR_VISIBLE_DEVICES=0,1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0
  -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0
  -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0
  -e VLLM_USE_RDNA2_FA=1 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1
  -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64
  -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0
  -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8
  -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10
  "$IMG" serve /model --served-model-name local-qwen-3.8-27b --host localhost --port "$PORT"
  --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq
  --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype "$KVD"
  --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching
  --enable-prompt-tokens-details --language-model-only --skip-mm-profiling
  --compilation-config '{"mode":3,"cudagraph_mode":"FULL_DECODE_ONLY"}' "${SPEC[@]}")

if [ "$DRY" = 1 ]; then printf '%q ' "${CMD[@]}"; echo; exit 0; fi

mkdir -p "$STATE_DIR"/hf "$STATE_DIR"/compile-cache "$STATE_DIR"/triton-cache
$DOCKER image inspect "$IMG" >/dev/null 2>&1 || $DOCKER pull "$IMG" >&2
DIGEST=$($DOCKER inspect --format '{{index .RepoDigests 0}}' "$IMG" 2>/dev/null || echo "unresolved(no RepoDigests)")
echo "RESOLVED_IMAGE_DIGEST $IMG $DIGEST $(date -u +%FT%TZ)" | tee -a "$RUN_DIR/image_digest.txt" >&2
$DOCKER rm -f vllm-v031 >/dev/null 2>&1 || true
exec "${CMD[@]}"
