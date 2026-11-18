#!/usr/bin/env bash
# Start llama-server for this exploration: HIP build, one GPU, Qwen3.8-27B UD-Q4_K_XL, MTP speculative decoding (3 drafts), 4 slots.
# Parameterised copy of the launch step of the arm launcher used in the run. It is not the as-run script: the checks
# for a start-to-start gap, the thermal guard and the pre-launch records are reduced to the ones listed below. The recorded
# command line is artifacts/cmdline.txt; the dry-run output of this script reproduces it apart from the environment prefix.
#
#   start_server.sh [--dry-run]       --dry-run prints the command and exits; nothing is started
#
# Environment variables (defaults in brackets). Every default path is made absolute before use.
#   LLAMA_HIP_SRC  llama.cpp build tree containing build/bin/llama-server   [$HOME/src/llama.cpp-hip]
#   MODEL_DIR      directory holding the GGUF                               [$HOME/models/qwen38-27b]
#   MODEL_FILE     model file                                               [Qwen3.8-27B-UD-Q4_K_XL.gguf]
#   RUN_DIR        output directory (server.log, cmdline.txt, ...)          [$PWD/run-a27]
#   BIND_HOST      listen address (the run used all interfaces)             [localhost]
#   PORT           listen port                                              [8400]
#   SLOTS, CTX_TOTAL  -np and -c; context per slot = CTX_TOTAL / SLOTS     [4] [196608]
#   THREADS        -t and -tb                                               [8]
#   GPU_DEVICES    HIP_VISIBLE_DEVICES (the run used the second card only)  [1]
#   DRAFT_MAX      --spec-draft-n-max                                       [3]
#   THERMAL_GUARD  path of a guard script; empty skips the guard            [the protocol's artifacts/thermal_guard.sh]
# The script starts a GPU workload. It is provided as a record of the launch procedure.
set -u
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "${PWD%/}" "${1#./}" ;; esac; }
: "${HOME:?HOME must be set}"
LLAMA_HIP_SRC="$(abspath "${LLAMA_HIP_SRC:-$HOME/src/llama.cpp-hip}")"
MODEL_DIR="$(abspath "${MODEL_DIR:-$HOME/models/qwen38-27b}")"
MODEL_FILE="${MODEL_FILE:-Qwen3.8-27B-UD-Q4_K_XL.gguf}"
RUN_DIR="$(abspath "${RUN_DIR:-./run-a27}")"
BIND_HOST="${BIND_HOST:-localhost}"; PORT="${PORT:-8400}"
SLOTS="${SLOTS:-4}"; CTX_TOTAL="${CTX_TOTAL:-196608}"; THREADS="${THREADS:-8}"
GPU_DEVICES="${GPU_DEVICES:-1}"; DRAFT_MAX="${DRAFT_MAX:-3}"
THERMAL_GUARD="${THERMAL_GUARD-$HERE/../../../../../protocols/P0001-serving-throughput-and-aider-measurement/artifacts/thermal_guard.sh}"
[ -n "$THERMAL_GUARD" ] && THERMAL_GUARD="$(abspath "$THERMAL_GUARD")"
MODEL="$MODEL_DIR/$MODEL_FILE"
BINDIR="$LLAMA_HIP_SRC/build/bin"; BIN="$BINDIR/llama-server"; ALIAS=local-qwen-27b

COMMON=(--host "$BIND_HOST" --port "$PORT" -np "$SLOTS" -c "$CTX_TOTAL" -b 4096 -ub 1024 -t "$THREADS" -tb "$THREADS"
        -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift
        --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4)
ARMF=(--alias "$ALIAS" -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max "$DRAFT_MAX")
ENVV=(env "HIP_VISIBLE_DEVICES=$GPU_DEVICES" "LD_LIBRARY_PATH=$BINDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")
CMD=("$BIN" -m "$MODEL" "${ARMF[@]}" "${COMMON[@]}")

if [ "$DRY" = 1 ]; then printf '%q ' "${ENVV[@]}" "${CMD[@]}"; echo; exit 0; fi

[ -f "$MODEL" ] || { echo "ABORT: model file missing: $MODEL" >&2; exit 2; }
[ -x "$BIN" ]   || { echo "ABORT: binary missing: $BIN" >&2; exit 2; }
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running" >&2; exit 9; }
[ -e "$RUN_DIR/server.pid" ] && { echo "ABORT: $RUN_DIR/server.pid exists; use a fresh RUN_DIR" >&2; exit 12; }
mkdir -p "$RUN_DIR"

# Thermal, memory and kernel-error guard (fails closed).
if [ -n "$THERMAL_GUARD" ]; then
  g="$("$THERMAL_GUARD")"; rc=$?; echo "$g" > "$RUN_DIR/guard_before.txt"; echo "$g"
  [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "ABORT: guard failed (rc=$rc)" >&2; exit 10; }
fi
{
  echo "alias=$ALIAS hip_visible_devices=$GPU_DEVICES slots=$SLOTS ctx_total=$CTX_TOTAL"
  echo "binary=$BIN sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"
  echo "source_git_head=$(git -C "$LLAMA_HIP_SRC" rev-parse HEAD 2>/dev/null || echo unavailable) dirty_entries=$(git -C "$LLAMA_HIP_SRC" --no-optional-locks status --porcelain 2>/dev/null | wc -l)"
  echo "model_file $(stat -c '%s bytes' "$MODEL") $(basename "$MODEL")"
  echo "model_sha256=not hashed"
} > "$RUN_DIR/invariants.txt"

date +%s.%N > "$RUN_DIR/launch_epoch.txt"
echo "$(date -u +%FT%TZ) launching a27" | tee "$RUN_DIR/start.time"
setsid nohup "${ENVV[@]}" "${CMD[@]}" > "$RUN_DIR/server.log" 2>&1 < /dev/null &
sleep 2
PID="$(pgrep -x llama-server | head -1)"; [ -n "$PID" ] || { echo "ABORT: server did not start" >&2; exit 13; }
echo "$PID" > "$RUN_DIR/server.pid"; tr '\0' ' ' < "/proc/$PID/cmdline" > "$RUN_DIR/cmdline.txt"; echo >> "$RUN_DIR/cmdline.txt"
echo "pid $PID"; cat "$RUN_DIR/cmdline.txt"
