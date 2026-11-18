#!/usr/bin/env bash
# Start llama-server for this exploration: Vulkan build (Mesa RADV), devices Vulkan0 and Vulkan1, --lazy-mode on.
# Parameterised copy of the launcher used in the run (it is not the as-run script; the recorded command line is
# artifacts/cmdline.txt and the dry-run output of this script reproduces it apart from the environment prefix and
# the bind host).
#
#   start_server.sh [--dry-run]       --dry-run prints the command and exits; nothing is started
#
# Environment variables (defaults in brackets). Every default path is made absolute before use.
#   LLAMA_VK_SRC  llama.cpp build tree containing build/bin/llama-server   [$HOME/src/llama.cpp-vulkan]
#   MODEL_DIR       directory holding the four-shard GGUF               [$HOME/models/flash-next/UD-IQ3_XXS]
#   MODEL_FILE      first shard                                          [Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf]
#   RUN_DIR         output directory (server.log, cmdline.txt, ...)      [$PWD/run-vulkan]
#   BIND_HOST       listen address (the run used all interfaces)         [localhost]
#   PORT            listen port                                           [8400]
#   SLOTS, CTX_TOTAL  -np and -c; context per slot = CTX_TOTAL / SLOTS   [4] [196608]
#   THREADS         -t and -tb                                            [8]
#   GPU_DEVICES     GGML_VK_VISIBLE_DEVICES / device list [0,1]
#   THERMAL_GUARD   path of thermal_guard.sh; empty skips the guard       [method/thermal_guard.sh]
#   MARKER_FILE     file holding the epoch of the previous server start   [$PWD/LAST_START]
#   MIN_START_INTERVAL_S  refuse to start sooner than this many seconds after the epoch in MARKER_FILE
#                   (a minimum start-to-start gap, not an idle time after stopping)   [900]
# The script starts a GPU workload. It is provided as a record of the launch procedure.
set -u
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "${PWD%/}" "${1#./}" ;; esac; }
: "${HOME:?HOME must be set}"
LLAMA_VK_SRC="$(abspath "${LLAMA_VK_SRC:-$HOME/src/llama.cpp-vulkan}")"
MODEL_DIR="$(abspath "${MODEL_DIR:-$HOME/models/flash-next/UD-IQ3_XXS}")"
MODEL_FILE="${MODEL_FILE:-Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf}"
RUN_DIR="$(abspath "${RUN_DIR:-./run-vulkan}")"
BIND_HOST="${BIND_HOST:-localhost}"; PORT="${PORT:-8400}"
SLOTS="${SLOTS:-4}"; CTX_TOTAL="${CTX_TOTAL:-196608}"; THREADS="${THREADS:-8}"
GPU_DEVICES="${GPU_DEVICES:-0,1}"
MARKER_FILE="$(abspath "${MARKER_FILE:-./LAST_START}")"; MIN_START_INTERVAL_S="${MIN_START_INTERVAL_S:-900}"
THERMAL_GUARD="${THERMAL_GUARD-$HERE/../../../../../method/thermal_guard.sh}"
[ -n "$THERMAL_GUARD" ] && THERMAL_GUARD="$(abspath "$THERMAL_GUARD")"
MODEL="$MODEL_DIR/$MODEL_FILE"
BINDIR="$LLAMA_VK_SRC/build/bin"; BIN="$BINDIR/llama-server"; ALIAS=local-flash-next-iq3-vulkan

COMMON=(--host "$BIND_HOST" --port "$PORT" -np "$SLOTS" -c "$CTX_TOTAL" -b 4096 -ub 1024 -t "$THREADS" -tb "$THREADS"
        -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift
        --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4)
ARMF=(--alias "$ALIAS" -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none)
ENVV=(env "GGML_VK_VISIBLE_DEVICES=$GPU_DEVICES" "LD_LIBRARY_PATH=$BINDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")
CMD=("$BIN" -m "$MODEL" "${ARMF[@]}" "${COMMON[@]}")

if [ "$DRY" = 1 ]; then printf '%q ' "${ENVV[@]}" "${CMD[@]}"; echo; exit 0; fi

[ -f "$MODEL" ] || { echo "ABORT: model file missing: $MODEL" >&2; exit 2; }
[ -x "$BIN" ]   || { echo "ABORT: binary missing: $BIN" >&2; exit 2; }
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running" >&2; exit 9; }
[ -e "$RUN_DIR/server.pid" ] && { echo "ABORT: $RUN_DIR/server.pid exists; use a fresh RUN_DIR" >&2; exit 12; }
mkdir -p "$RUN_DIR"

# Minimum interval between server starts (start to start; the time since the previous server stopped is not checked).
if [ -f "$MARKER_FILE" ]; then
  last="$(cat "$MARKER_FILE")"; [[ "$last" =~ ^[0-9]+$ ]] || { echo "ABORT: $MARKER_FILE is not an epoch" >&2; exit 15; }
  [ $(( $(date +%s) - last )) -ge "$MIN_START_INTERVAL_S" ] || { echo "ABORT: less than $MIN_START_INTERVAL_S s since the previous start" >&2; exit 15; }
fi
# Thermal, memory and kernel-error guard (fails closed).
if [ -n "$THERMAL_GUARD" ]; then
  g="$("$THERMAL_GUARD")"; rc=$?; echo "$g" > "$RUN_DIR/guard_before.txt"; echo "$g"
  [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "ABORT: guard failed (rc=$rc)" >&2; exit 10; }
fi
# Exactly two RADV V620 devices and no llvmpipe device must be listed before anything is launched.
DL=$(env "GGML_VK_VISIBLE_DEVICES=$GPU_DEVICES" "LD_LIBRARY_PATH=$BINDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" "$BIN" -dev Vulkan0,Vulkan1 --list-devices 2>&1)
[ "$(grep -c 'Radeon Pro V620 (RADV NAVI21)' <<<"$DL")" = 2 ] && ! grep -qi llvmpipe <<<"$DL" || { echo "ABORT: device list is not exactly two V620 RADV devices:" >&2; echo "$DL" >&2; exit 14; }
{
  echo "arm=vulkan alias=$ALIAS gpu_devices=$GPU_DEVICES slots=$SLOTS ctx_total=$CTX_TOTAL"
  echo "binary=$BIN sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"
  echo "source_git_head=$(git -C "$LLAMA_VK_SRC" rev-parse HEAD 2>/dev/null || echo unavailable) dirty_entries=$(git -C "$LLAMA_VK_SRC" --no-optional-locks status --porcelain 2>/dev/null | wc -l)"
  for f in "$MODEL_DIR"/*.gguf; do echo "model_file $(stat -c '%s bytes' "$f") $(basename "$f")"; done
  echo "model_sha256=not hashed"
} > "$RUN_DIR/invariants.txt"

date +%s > "$MARKER_FILE"; date +%s.%N > "$RUN_DIR/launch_epoch.txt"
echo "$(date -u +%FT%TZ) launching vulkan" | tee "$RUN_DIR/start.time"
setsid nohup "${ENVV[@]}" "${CMD[@]}" > "$RUN_DIR/server.log" 2>&1 < /dev/null &
sleep 2
PID="$(pgrep -x llama-server | head -1)"; [ -n "$PID" ] || { echo "ABORT: server did not start" >&2; exit 13; }
echo "$PID" > "$RUN_DIR/server.pid"; tr '\0' ' ' < "/proc/$PID/cmdline" > "$RUN_DIR/cmdline.txt"; echo >> "$RUN_DIR/cmdline.txt"
echo "pid $PID"; cat "$RUN_DIR/cmdline.txt"
