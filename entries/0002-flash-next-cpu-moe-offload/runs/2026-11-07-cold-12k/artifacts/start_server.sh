#!/usr/bin/env bash
# Start llama-server for E0003: HIP build, UD-Q3_K_XL, full offload with the experts of 8 layers on the CPU (--n-cpu-moe 8),
# default mmap load, --lazy-mode on. Parameterised copy of the launcher used in the run (it is not the as-run script; the
# as-run command line is artifacts/cmdline.txt, and --dry-run of this script prints the same flags).
#
#   start_server.sh [--dry-run]       --dry-run prints the command and exits; nothing is started
#
# Environment variables (defaults in brackets). Every default path is made absolute before use.
#   LLAMA_HIP_SRC  llama.cpp build tree containing build/bin/llama-server   [$HOME/src/llama.cpp-hip]
#   MODEL_DIR      directory holding the four-shard GGUF                    [$HOME/models/flash-next/UD-Q3_K_XL]
#   MODEL_FILE     first shard                                              [Qwen3.8-Flash-Next-UD-Q3_K_XL-00001-of-00004.gguf]
#   LOG            server log file                                          [$PWD/server.log]
#   BIND_HOST, PORT  listen address and port                                [localhost] [8400]
#   CTX            -c (one slot, so also the context per slot)              [32768]
#   THREADS        -t and -tb                                               [8]
#   GPU_DEVICES    HIP_VISIBLE_DEVICES                                      [0,1]
#   EXTRA_ARGS     further server flags; the run used "--n-cpu-moe 8"       [--n-cpu-moe 8]
# The script starts a GPU workload and prints the server PID. It is provided as a record of the launch procedure.
set -u
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "${PWD%/}" "${1#./}" ;; esac; }
: "${HOME:?HOME must be set}"
LLAMA_HIP_SRC="$(abspath "${LLAMA_HIP_SRC:-$HOME/src/llama.cpp-hip}")"
MODEL_DIR="$(abspath "${MODEL_DIR:-$HOME/models/flash-next/UD-Q3_K_XL}")"
MODEL_FILE="${MODEL_FILE:-Qwen3.8-Flash-Next-UD-Q3_K_XL-00001-of-00004.gguf}"
LOG="$(abspath "${LOG:-./server.log}")"
BIND_HOST="${BIND_HOST:-localhost}"; PORT="${PORT:-8400}"
CTX="${CTX:-32768}"; THREADS="${THREADS:-8}"; GPU_DEVICES="${GPU_DEVICES:-0,1}"
EXTRA_ARGS="${EXTRA_ARGS---n-cpu-moe 8}"
BINDIR="$LLAMA_HIP_SRC/build/bin"; BIN="$BINDIR/llama-server"; MODEL="$MODEL_DIR/$MODEL_FILE"

# EXTRA_ARGS is deliberately word-split.
# shellcheck disable=SC2206
CMD=("$BIN" -m "$MODEL" --host "$BIND_HOST" --port "$PORT" --alias local-flash-next
     -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --fit on --fit-target 2048
     -c "$CTX" -np 1 -b 4096 -ub 1024 -t "$THREADS" -tb "$THREADS"
     -ctk q8_0 -ctv q8_0 -fa on --spec-type none
     --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift
     --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0
     $EXTRA_ARGS)
ENVV=(env "HIP_VISIBLE_DEVICES=$GPU_DEVICES" "LD_LIBRARY_PATH=$BINDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")

if [ "$DRY" = 1 ]; then printf '%q ' "${ENVV[@]}" "${CMD[@]}"; echo; exit 0; fi

[ -f "$MODEL" ] || { echo "ABORT: model file missing: $MODEL" >&2; exit 2; }
[ -x "$BIN" ]   || { echo "ABORT: binary missing: $BIN" >&2; exit 2; }
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running" >&2; exit 9; }
setsid nohup "${ENVV[@]}" "${CMD[@]}" > "$LOG" 2>&1 < /dev/null &
echo $!
