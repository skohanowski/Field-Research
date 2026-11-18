#!/usr/bin/env bash
# Start the Strata server (HIP engine, two GPUs, layer split auto, 4 slots, 49152 tokens of context per slot).
# Renders strata-config.template.json (same keys and values as config-as-run.json) into RUN_DIR and launches
# `strata.py serve --profile <config>`.
# Parameterised copy of the launcher used in the run; it is not the as-run script. Difference from the as-run
# launcher: this copy runs the thermal guard before the launch (the as-run launcher did not; the guard ran before
# every benchmark seed).
#
#   start_strata.sh [--dry-run]       --dry-run prints the resolved paths and the launch command and exits
#
# Environment variables (defaults in brackets). Every path below is made absolute BEFORE the script changes
# directory into STRATA_SRC; the server is started from there, so a relative path would otherwise resolve against
# the wrong directory.
#   STRATA_SRC      Strata source tree with strata.py and build-hip/strata   [$HOME/src/strata]
#   STRATA_PYTHON   Python interpreter for strata.py (a command name is resolved through PATH)   [python3]
#   STRATA_PACK     converted weight pack for UD-IQ3_XXS                      [$HOME/strata/packs/ud-iq3_xxs]
#   EXPERT_PROFILE  expert-profile.bin built in an earlier smoke stage        [$HOME/strata/expert-profile.bin]
#                   (not included in this repository; how it was built is not recorded in the sources read)
#   MODEL_DIR, MODEL_FILE   the GGUF shards served by the llama.cpp explorations   [$HOME/models/flash-next/UD-IQ3_XXS]
#                   [Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf]
#   ROCM_LIB        ROCm library directory                                    [/opt/rocm/lib]
#   RUN_DIR         output directory (config.json, server.log, cmdline.txt)   [$PWD/run-strata]
#   BIND_HOST, PORT listen address and port (the run used the loopback address)   [localhost] [8500]
#   THERMAL_GUARD   path of thermal_guard.sh; empty skips the guard           [method/thermal_guard.sh]
#   MARKER_FILE     file holding the epoch of the previous server start       [$PWD/LAST_START]
#   MIN_START_INTERVAL_S  refuse to start sooner than this many seconds after the epoch in MARKER_FILE
#                   (a minimum start-to-start gap, not an idle time after stopping)   [900]
# The script starts a GPU workload. It is provided as a record of the launch procedure.
set -u
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
abspath() { case "$1" in /*) printf '%s' "$1" ;; *) printf '%s/%s' "${PWD%/}" "${1#./}" ;; esac; }
: "${HOME:?HOME must be set}"
STRATA_SRC="$(abspath "${STRATA_SRC:-$HOME/src/strata}")"
STRATA_PACK="$(abspath "${STRATA_PACK:-$HOME/strata/packs/ud-iq3_xxs}")"
EXPERT_PROFILE="$(abspath "${EXPERT_PROFILE:-$HOME/strata/expert-profile.bin}")"
MODEL_DIR="$(abspath "${MODEL_DIR:-$HOME/models/flash-next/UD-IQ3_XXS}")"
MODEL_FILE="${MODEL_FILE:-Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf}"
ROCM_LIB="$(abspath "${ROCM_LIB:-/opt/rocm/lib}")"
RUN_DIR="$(abspath "${RUN_DIR:-./run-strata}")"
MARKER_FILE="$(abspath "${MARKER_FILE:-./LAST_START}")"
STRATA_PYTHON="${STRATA_PYTHON:-python3}"
case "$STRATA_PYTHON" in */*) STRATA_PYTHON="$(abspath "$STRATA_PYTHON")" ;; esac
BIND_HOST="${BIND_HOST:-localhost}"; PORT="${PORT:-8500}"
MIN_START_INTERVAL_S="${MIN_START_INTERVAL_S:-900}"
THERMAL_GUARD="${THERMAL_GUARD-$HERE/../../../../../method/thermal_guard.sh}"
[ -n "$THERMAL_GUARD" ] && THERMAL_GUARD="$(abspath "$THERMAL_GUARD")"
CFG="$RUN_DIR/config.json"
LAUNCH=(setsid nohup env "LD_LIBRARY_PATH=$ROCM_LIB" "STRATA_HIP_ADAPT_KERNEL_COPY=1"
        "$STRATA_PYTHON" "$STRATA_SRC/strata.py" serve --profile "$CFG" --host "$BIND_HOST" --port "$PORT")

if [ "$DRY" = 1 ]; then
  for v in STRATA_SRC STRATA_PACK EXPERT_PROFILE MODEL_DIR ROCM_LIB RUN_DIR MARKER_FILE THERMAL_GUARD CFG; do printf '%s=%s\n' "$v" "${!v}"; done
  printf 'cd %q && ' "$STRATA_SRC"; printf '%q ' "${LAUNCH[@]}"; printf '> %q 2>&1\n' "$RUN_DIR/server.log"
  exit 0
fi

[ -x "$STRATA_SRC/build-hip/strata" ] && [ -f "$STRATA_SRC/strata.py" ] || { echo "ABORT: Strata build missing under $STRATA_SRC" >&2; exit 2; }
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is running" >&2; exit 9; }
pgrep -f 'strata\.py serve' >/dev/null && { echo "ABORT: a Strata server is running" >&2; exit 9; }
[ -e "$RUN_DIR/server.pid" ] && { echo "ABORT: $RUN_DIR/server.pid exists; use a fresh RUN_DIR" >&2; exit 12; }
mkdir -p "$RUN_DIR"
# Minimum interval between server starts (start to start; the time since the previous server stopped is not checked).
if [ -f "$MARKER_FILE" ]; then
  last="$(cat "$MARKER_FILE")"; [[ "$last" =~ ^[0-9]+$ ]] || { echo "ABORT: $MARKER_FILE is not an epoch" >&2; exit 15; }
  [ $(( $(date +%s) - last )) -ge "$MIN_START_INTERVAL_S" ] || { echo "ABORT: less than $MIN_START_INTERVAL_S s since the previous start" >&2; exit 15; }
fi
if [ -n "$THERMAL_GUARD" ]; then
  g="$("$THERMAL_GUARD")"; rc=$?; echo "$g" > "$RUN_DIR/guard_before.txt"; echo "$g"
  [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "ABORT: guard failed (rc=$rc)" >&2; exit 10; }
fi
sed -e "s#@STRATA_SRC@#$STRATA_SRC#g" -e "s#@STRATA_PACK@#$STRATA_PACK#g" -e "s#@MODEL_DIR@#$MODEL_DIR#g" \
    -e "s#@MODEL_FILE@#$MODEL_FILE#g" -e "s#@EXPERT_PROFILE@#$EXPERT_PROFILE#g" -e "s#@ROCM_LIB@#$ROCM_LIB#g" \
    -e "s#@RUN_DIR@#$RUN_DIR#g" -e "s#@BIND_HOST@#$BIND_HOST#g" -e "s#@PORT@#$PORT#g" \
    "$HERE/strata-config.template.json" > "$CFG"
date +%s > "$MARKER_FILE"; date +%s.%N > "$RUN_DIR/launch_epoch.txt"
echo "$(date -u +%FT%TZ) launching strata" | tee "$RUN_DIR/start.time"
cd "$STRATA_SRC" || exit 2
"${LAUNCH[@]}" > "$RUN_DIR/server.log" 2>&1 < /dev/null &
PID=$!; sleep 2
kill -0 "$PID" 2>/dev/null || { echo "ABORT: server exited at once; see $RUN_DIR/server.log" >&2; exit 13; }
echo "$PID" > "$RUN_DIR/server.pid"; tr '\0' ' ' < "/proc/$PID/cmdline" > "$RUN_DIR/cmdline.txt"; echo >> "$RUN_DIR/cmdline.txt"
echo "pid $PID port $PORT"
