#!/usr/bin/env bash
# Parameterised copy of the launcher used for this run (vLLM 0.31.0+rdna container, Qwen3.8-27B GPTQ 4-bit, tensor parallel 2).
# The as-run script is not stored in the run folder; the flags and environment below are taken from the
# recorded container arguments (launch-args-as-run.json) and from the as-run script text (launch-diff-as-run.txt).
#
# Variables (defaults in brackets):
#   MODEL_DIR   directory of the GPTQ model, mounted read-only at /model      [required]
#   STATE_DIR   directory for the HF, compile and triton caches                [required]
#   RUN_DIR     where image-digest.txt is appended                              [current directory]
#   MTP         number of MTP draft tokens; 0 disables speculative decoding     [2]
#   KVD         --kv-cache-dtype; 'auto' (fp16 KV) was used. 'int8' is not a
#               valid choice in 0.31, 'fp8' is rejected by RDNA_ATTN            [auto]
#   BIND_HOST   address the API server binds (loopback in the run)             [localhost]
#   PORT        API port                                                        [8300]
#   NAME        container name                                                  [vllm-v031]
#   IMG         image reference                                                 [docker.io/blivioniag/vllm-rdna:v0.31.0-extras]
#   LIBAMD_SMI  libamd_smi preloaded into the container (see README)            [/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0]
# The as-run script pulled the image if absent and ran docker through sudo; both are kept.
set -euo pipefail
MODEL_DIR=${MODEL_DIR:?set MODEL_DIR}
STATE_DIR=${STATE_DIR:?set STATE_DIR}
RUN_DIR=${RUN_DIR:-$PWD}
MTP=${MTP:-2}
KVD=${KVD:-auto}
BIND_HOST=${BIND_HOST:-localhost}
PORT=${PORT:-8300}
NAME=${NAME:-vllm-v031}
IMG=${IMG:-docker.io/blivioniag/vllm-rdna:v0.31.0-extras}
LIBAMD_SMI=${LIBAMD_SMI:-/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0}

sudo docker image inspect "$IMG" >/dev/null 2>&1 || sudo docker pull "$IMG" >&2
DIGEST=$(sudo docker inspect --format '{{index .RepoDigests 0}}' "$IMG" 2>/dev/null || echo "unresolved(no RepoDigests)")
echo "RESOLVED_IMAGE_DIGEST $IMG $DIGEST $(date -u +%FT%TZ)" | tee -a "$RUN_DIR/image_digest.txt" >&2
mkdir -p "$STATE_DIR"/{hf,compile-cache,triton-cache}
sudo docker rm -f "$NAME" >/dev/null 2>&1 || true

if [ "$MTP" != "0" ]; then
  SPEC=(--speculative-config "{\"method\":\"mtp\",\"num_speculative_tokens\":$MTP}")
else
  SPEC=()
fi

exec sudo docker run -d --name "$NAME" --network=host --ipc=host --shm-size 16g \
  --device /dev/kfd --device /dev/dri \
  --group-add "$(getent group render | cut -d: -f3)" --group-add "$(getent group video | cut -d: -f3)" \
  --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no \
  -v "$MODEL_DIR":/model:ro -v "$STATE_DIR"/hf:"$CONTAINER_HF_CACHE" \
  -v "$STATE_DIR"/compile-cache:/compile-cache -v "$STATE_DIR"/triton-cache:/triton-cache \
  -e LD_PRELOAD="$LIBAMD_SMI" -e HIP_VISIBLE_DEVICES=0,1 -e ROCR_VISIBLE_DEVICES=0,1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0 \
  -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0 \
  -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0 \
  -e VLLM_USE_RDNA2_FA=1 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1 \
  -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64 \
  -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0 \
  -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8 \
  -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10 \
  "$IMG" serve /model --served-model-name local-qwen-3.8-27b --host "$BIND_HOST" --port "$PORT" \
  --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq \
  --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype "$KVD" \
  --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching \
  --enable-prompt-tokens-details --language-model-only --skip-mm-profiling \
  --compilation-config '{"mode":3,"cudagraph_mode":"FULL_DECODE_ONLY"}' "${SPEC[@]}"
