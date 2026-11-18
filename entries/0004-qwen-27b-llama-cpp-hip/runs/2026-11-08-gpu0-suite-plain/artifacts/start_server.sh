#!/usr/bin/env bash
# Start llama-server for E0004: Qwen3.8-27B UD-Q4_K_XL, HIP build, no speculative decoding, one GPU.
# Parameterised reconstruction of the launch line recorded in cmdline.txt. It is not the as-run wrapper (that
# wrapper is not part of this repository); --dry-run prints the command so it can be compared with cmdline.txt.
#
#   start_server.sh [--dry-run]
#
# Variables (defaults reproduce runs/2026-11-07-single-stream; the other runs differ as listed below):
#   LLAMA_SRC          llama.cpp tree containing build/bin/llama-server        [$HOME/src/llama.cpp]
#   MODEL_DIR          directory with the model and projector GGUF files       [$HOME/models/qwen38-27b]
#   GPU_ID             device id for HIP_VISIBLE_DEVICES and ROCR_VISIBLE_DEVICES (one GPU)   [required]
#   PORT               listen port                                             [8102]
#   BIND_HOST          listen address                                          [localhost]
#   SLOTS, CTX_TOTAL   -np and -c (unified KV, so -c is the pool for all slots)  [1] [196608]
#   CTX_CHECKPOINTS    --ctx-checkpoints                                       [8]
#   CACHE_RAM_MIB      -cram                                                   [16384]
#   SLOT_SIMILARITY    --slot-prompt-similarity; empty omits the flag           [0.7]
#   SPEC_DRAFT_N_MAX   --spec-draft-n-max (inert with --spec-type none)         [3]
#   THREADS            -t and -tb                                              [8]
#   EXTRA_ARGS         appended verbatim                                       []
#   LOG                server log path                                         [$PWD/server.log]
#
# Values of the three runs:
#   2026-11-07-single-stream  SLOTS=1 CTX_TOTAL=196608 CTX_CHECKPOINTS=8 CACHE_RAM_MIB=16384 SLOT_SIMILARITY=0.7 PORT=8102 (GPU1)
#   2026-11-08-78k            SLOTS=1 CTX_TOTAL=98304  CTX_CHECKPOINTS=8 CACHE_RAM_MIB=16384 SLOT_SIMILARITY=0.7 PORT=8102 (GPU1)
#   2026-11-08-gpu0-suite     SLOTS=3 CTX_TOTAL=294912 CTX_CHECKPOINTS=4 CACHE_RAM_MIB=8192  SLOT_SIMILARITY= PORT=11435 (GPU0)
#                             SPEC_DRAFT_N_MAX=4 EXTRA_ARGS="--presence-penalty 0.0 --frequency-penalty 0.0"
#                             (flag order in that run's cmdline.txt differs; the set of flags is the same apart from these)
set -euo pipefail

LLAMA_SRC=$(cd "${LLAMA_SRC:-$HOME/src/llama.cpp}" && pwd)
MODEL_DIR=$(cd "${MODEL_DIR:-$HOME/models/qwen38-27b}" && pwd)
: "${GPU_ID:?set GPU_ID to the device to use}"
PORT=${PORT:-8102}
BIND_HOST=${BIND_HOST:-localhost}
SLOTS=${SLOTS:-1}
CTX_TOTAL=${CTX_TOTAL:-196608}
CTX_CHECKPOINTS=${CTX_CHECKPOINTS:-8}
CACHE_RAM_MIB=${CACHE_RAM_MIB:-16384}
SLOT_SIMILARITY=${SLOT_SIMILARITY-0.7}
SPEC_DRAFT_N_MAX=${SPEC_DRAFT_N_MAX:-3}
THREADS=${THREADS:-8}
EXTRA_ARGS=${EXTRA_ARGS:-}
LOG=${LOG:-$PWD/server.log}

args=(
  -m "$MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf"
  -ngl 99 -c "$CTX_TOTAL" --kv-unified --no-cache-idle-slots -np "$SLOTS"
  --cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on -fit off
  --spec-type none --spec-draft-n-max "$SPEC_DRAFT_N_MAX"
  --mmproj "$MODEL_DIR/mmproj-F16.gguf" --no-mmproj-offload
  --ctx-checkpoints "$CTX_CHECKPOINTS"
)
if [ -n "$SLOT_SIMILARITY" ]; then args+=(--slot-prompt-similarity "$SLOT_SIMILARITY"); fi
args+=(
  -cram "$CACHE_RAM_MIB" --no-context-shift --jinja
  --reasoning off --reasoning-budget 0
  --temp 0.2 --top-p 0.8 --top-k 20 --min-p 0.0 --repeat-penalty 1.0
  -t "$THREADS" -tb "$THREADS" --host "$BIND_HOST" --port "$PORT"
)

if [ "${1:-}" = "--dry-run" ]; then
  echo "HIP_VISIBLE_DEVICES=$GPU_ID ROCR_VISIBLE_DEVICES=$GPU_ID $LLAMA_SRC/build/bin/llama-server ${args[*]} $EXTRA_ARGS"
  exit 0
fi

export HIP_VISIBLE_DEVICES=$GPU_ID ROCR_VISIBLE_DEVICES=$GPU_ID
# shellcheck disable=SC2086
exec "$LLAMA_SRC/build/bin/llama-server" "${args[@]}" $EXTRA_ARGS >"$LOG" 2>&1
