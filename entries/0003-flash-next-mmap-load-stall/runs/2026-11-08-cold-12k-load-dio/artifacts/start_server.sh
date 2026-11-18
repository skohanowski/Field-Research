#!/usr/bin/env bash
# Parameterised copy of the launcher used for this run (not the as-run script).
# The flags below reproduce artifacts/cmdline.txt.
#
# Usage: start_server.sh [--dry-run]
#
# Environment (defaults in brackets):
#   LLAMA_BIN_DIR   directory holding llama-server and its libraries   [required]
#   MODEL_DIR       directory holding the four UD-IQ3_XXS GGUF shards  [required]
#   RUN_DIR         output directory for server.log and cmdline.txt    [./run]
#   LOOPBACK        bind address (a loopback address)                  [required]
#   PORT            listen port                                        [8400]
#   CTX, NP         context size and slot count (cells of the protocol) [32768, 1]
#   LOAD_MODE       llama-server --load-mode value                     [dio]
#   EXTRA_FLAGS     appended flags                                     []
#
# The as-run launcher also checked for a running llama-server, enforced 900 s
# since the previous server start, ran a thermal guard, recorded disk-sector and
# meminfo baselines and started a monitor; those helpers are not included.
# No HSA_ENABLE_SDMA setting is made (the ROCm default applies).
set -eu
: "${LLAMA_BIN_DIR:?set LLAMA_BIN_DIR}"
: "${MODEL_DIR:?set MODEL_DIR}"
: "${LOOPBACK:?set LOOPBACK}"
RUN_DIR="${RUN_DIR:-./run}"; PORT="${PORT:-8400}"
CTX="${CTX:-32768}"; NP="${NP:-1}"; LOAD_MODE="${LOAD_MODE:-dio}"; EXTRA_FLAGS="${EXTRA_FLAGS:-}"
export LD_LIBRARY_PATH="$LLAMA_BIN_DIR:${LD_LIBRARY_PATH:-}"
export HIP_VISIBLE_DEVICES=0,1
UNI=""; [ "$NP" -gt 1 ] && UNI="--kv-unified"
CMD=("$LLAMA_BIN_DIR/llama-server" -m "$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf"
  --host "$LOOPBACK" --port "$PORT" --alias local-flash-next
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on
  -c "$CTX" -np "$NP" $UNI -b 4096 -ub 1024 -t 8 -tb 8
  -ctk q8_0 -ctv q8_0 -fa on --spec-type none
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0
  -lv 4 $EXTRA_FLAGS --load-mode "$LOAD_MODE")
if [ "${1:-}" = "--dry-run" ]; then printf '%s ' "${CMD[@]}"; echo; exit 0; fi
RUN_DIR="$(mkdir -p "$RUN_DIR" && cd "$RUN_DIR" && pwd)"
date -u +%FT%TZ > "$RUN_DIR/start.time"
setsid nohup "${CMD[@]}" > "$RUN_DIR/server.log" 2>&1 < /dev/null &
echo $! > "$RUN_DIR/server.pid"
echo "pid $(cat "$RUN_DIR/server.pid")"
