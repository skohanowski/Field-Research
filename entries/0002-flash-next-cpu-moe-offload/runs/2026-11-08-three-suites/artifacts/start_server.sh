#!/usr/bin/env bash
# Start llama-server for this exploration: HIP build, IQ3_XXS, all 49 layers offloaded, --n-cpu-moe 8,
# --lazy-mode on (default mmap load), SDMA left at its default.
# Parameterised copy of the launcher used in the run. It is not the as-run script: the as-run launcher took
# the run directory, cell name, context, slots and extra flags as positional arguments and is not stored here.
# The recorded command lines are artifacts/S*/cmdline.txt; this script with the matching variables prints the same flags.
#
#   start_server.sh [--dry-run]       --dry-run prints the command and exits; nothing is started
#
# Environment variables (defaults in brackets). Every default path is made absolute before use.
#   LLAMA_SRC      llama.cpp build tree containing build/bin/llama-server   [$HOME/src/llama.cpp-hip]
#   MODEL_DIR      directory holding the four-shard GGUF                    [$HOME/models/flash-next/UD-IQ3_XXS]
#   MODEL_FILE     first shard   [Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf]
#   RUN_DIR        output directory (server.log, cmdline.txt)               [$PWD/run]
#   PORT           listen port (the run bound localhost)                    [8400]
#   CTX, SLOTS     -c and -np; SLOTS > 1 adds --kv-unified                 [S1: 32768 and 1; S2: 98304 and 1; S3: 196608 and 2]
#   N_CPU_MOE      value of --n-cpu-moe                                      [8]
#   THREADS        -t and -tb                                                [8]
#   GPU_DEVICES    HIP_VISIBLE_DEVICES                                       [0,1]
#   MARKER_FILE    file holding the epoch of the previous server start      [$PWD/LAST_START]
#   MIN_START_INTERVAL_S  refuse to start sooner than this many seconds after the epoch in MARKER_FILE
#                  (a minimum start-to-start gap, not an idle time after stopping)  [900]
# The script starts a GPU workload. It is provided as a record of the launch procedure.
set -u
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "${PWD%/}" "${1#./}" ;; esac; }
: "${HOME:?HOME must be set}"
LLAMA_SRC="$(abspath "${LLAMA_SRC:-$HOME/src/llama.cpp-hip}")"
MODEL_DIR="$(abspath "${MODEL_DIR:-$HOME/models/flash-next/UD-IQ3_XXS}")"
MODEL_FILE="${MODEL_FILE:-Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf}"
RUN_DIR="$(abspath "${RUN_DIR:-./run}")"
PORT="${PORT:-8400}"; CTX="${CTX:-32768}"; SLOTS="${SLOTS:-1}"; N_CPU_MOE="${N_CPU_MOE:-8}"
THREADS="${THREADS:-8}"; GPU_DEVICES="${GPU_DEVICES:-0,1}"
MARKER_FILE="$(abspath "${MARKER_FILE:-./LAST_START}")"; MIN_START_INTERVAL_S="${MIN_START_INTERVAL_S:-900}"
BIN="$LLAMA_SRC/build/bin/llama-server"
UNI=(); [ "$SLOTS" -gt 1 ] && UNI=(--kv-unified)
CMD=("$BIN" -m "$MODEL_DIR/$MODEL_FILE" --host localhost --port "$PORT" --alias local-flash-next
     -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on
     -c "$CTX" -np "$SLOTS" "${UNI[@]}" -b 4096 -ub 1024 -t "$THREADS" -tb "$THREADS"
     -ctk q8_0 -ctv q8_0 -fa on --spec-type none
     --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift
     --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0
     -lv 4 --n-cpu-moe "$N_CPU_MOE")
if [ "$DRY" = 1 ]; then
  echo "HIP_VISIBLE_DEVICES=$GPU_DEVICES LD_LIBRARY_PATH=$LLAMA_SRC/build/bin ${CMD[*]}"; exit 0
fi
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running"; exit 9; }
LAST="$(cat "$MARKER_FILE" 2>/dev/null || echo 0)"; NOW="$(date +%s)"
[ $((NOW - LAST)) -ge "$MIN_START_INTERVAL_S" ] || { echo "ABORT: only $((NOW - LAST)) s since previous server start"; exit 15; }
mkdir -p "$RUN_DIR"
export LD_LIBRARY_PATH="$LLAMA_SRC/build/bin:${LD_LIBRARY_PATH:-}" HIP_VISIBLE_DEVICES="$GPU_DEVICES"
date +%s > "$MARKER_FILE"
echo "$(date -u +%FT%TZ) launching" | tee "$RUN_DIR/start.time"
setsid nohup "${CMD[@]}" > "$RUN_DIR/server.log" 2>&1 < /dev/null &
sleep 2
PID="$(pgrep -x llama-server | head -1)"; [ -n "$PID" ] || { echo "ABORT: server did not start"; exit 13; }
echo "$PID" > "$RUN_DIR/server.pid"; tr '\0' ' ' < "/proc/$PID/cmdline" > "$RUN_DIR/cmdline.txt"; echo >> "$RUN_DIR/cmdline.txt"
echo "pid $PID"
