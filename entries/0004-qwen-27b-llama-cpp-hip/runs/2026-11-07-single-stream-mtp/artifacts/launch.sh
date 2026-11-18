#!/usr/bin/env bash
# Launch llama-server for Qwen3.8-27B UD-Q4_K_XL with MTP speculative decoding on one GPU.
# Consolidated, parameterised copy of the flag set recorded in the runs' cmdline.txt files.
# It is not the wrapper that ran: the as-run wrappers read the flag line from other scripts
# at run time, enforced a 900 s gap since the previous start and ran the thermal guard.
#
# usage: launch.sh [--dry-run]
#   --dry-run  print the command line and exit (the default for review; nothing is started)
#   --run      start the server in the background and print its process id
#
# Variables (defaults in brackets; the values of each recorded run are in that run's run.md):
#   LLAMA_SRC       llama.cpp checkout containing build/bin/llama-server [./llama.cpp]
#   MODEL_DIR       directory with the model and projector files [./models]
#   MODEL_FILE      [Qwen3.8-27B-UD-Q4_K_XL.gguf]
#   MMPROJ_FILE     [mmproj-F16.gguf]
#   GPU_UUID        runtime identifier of the one GPU to use (required with --run)
#   HOST, PORT      [localhost] [8102]
#   NP, CTX         slots and total (unified) context [1] [196608]
#   SPEC_N          --spec-draft-n-max [3]
#   BATCH_FLAGS     extra batch flags, for example "-b 4096 -ub 1024" [empty]
#   CRAM            --cache-ram in MiB [16384]
#   CTX_CKPT        --ctx-checkpoints [8]
#   SLOT_SIM        --slot-prompt-similarity, empty to omit [0.7]
#   PENALTY_FLAGS   extra sampling flags, for example "--presence-penalty 0.0 --frequency-penalty 0.0" [empty]
#   THREADS         -t and -tb [8]
#   LOG             server log path for --run [./server.log]
set -euo pipefail

LLAMA_SRC=${LLAMA_SRC:-./llama.cpp}
MODEL_DIR=${MODEL_DIR:-./models}
MODEL_FILE=${MODEL_FILE:-Qwen3.8-27B-UD-Q4_K_XL.gguf}
MMPROJ_FILE=${MMPROJ_FILE:-mmproj-F16.gguf}
HOST=${HOST:-localhost}
PORT=${PORT:-8102}
NP=${NP:-1}
CTX=${CTX:-196608}
SPEC_N=${SPEC_N:-3}
BATCH_FLAGS=${BATCH_FLAGS:-}
CRAM=${CRAM:-16384}
CTX_CKPT=${CTX_CKPT:-8}
SLOT_SIM=${SLOT_SIM-0.7}
PENALTY_FLAGS=${PENALTY_FLAGS:-}
THREADS=${THREADS:-8}
LOG=${LOG:-./server.log}
MODE=${1:---dry-run}

BIN="$LLAMA_SRC/build/bin/llama-server"
args=(-m "$MODEL_DIR/$MODEL_FILE" -ngl 99 -c "$CTX" --kv-unified --no-cache-idle-slots -np "$NP"
  --cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on -fit off
  --spec-type draft-mtp --spec-draft-n-max "$SPEC_N"
  --mmproj "$MODEL_DIR/$MMPROJ_FILE" --no-mmproj-offload
  --ctx-checkpoints "$CTX_CKPT")
if [ -n "$SLOT_SIM" ]; then args+=(--slot-prompt-similarity "$SLOT_SIM"); fi
args+=(-cram "$CRAM" --no-context-shift --jinja --reasoning off --reasoning-budget 0
  --temp 0.2 --top-p 0.8 --top-k 20 --min-p 0.0)
# shellcheck disable=SC2206
args+=($PENALTY_FLAGS)
args+=(--repeat-penalty 1.0 -t "$THREADS" -tb "$THREADS" --host "$HOST" --port "$PORT")
# shellcheck disable=SC2206
args+=($BATCH_FLAGS)

case "$MODE" in
  --dry-run)
    printf '%s' "$BIN"; printf ' %s' "${args[@]}"; printf '\n' ;;
  --run)
    : "${GPU_UUID:?GPU_UUID is required with --run}"
    HIP_VISIBLE_DEVICES=$GPU_UUID ROCR_VISIBLE_DEVICES=$GPU_UUID \
      setsid nohup "$BIN" "${args[@]}" >"$LOG" 2>&1 &
    echo $! ;;
  *) echo "usage: $0 [--dry-run|--run]" >&2; exit 2 ;;
esac
