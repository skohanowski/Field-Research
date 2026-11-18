#!/bin/bash
# Parameterised copy of the launcher used for this run (not the as-run script: the original also sourced a
# machine-specific thermal guard, VRAM reader and monitor, and wrote a start-time marker; those are reduced here
# to the checks named below). The server invocation is the as-run command line in cmdline.txt.
#
# usage: launch.sh RUN_DIR CELL CTX NP "EXTRA FLAGS"
# as run: launch.sh "$RUN_DIR" F4_ncmoe4 32768 1 "--n-cpu-moe 4"
#
# Variables (defaults in brackets):
#   BUILD_DIR   directory holding llama-server and its libraries      [required]
#   MODEL       first shard of the GGUF (UD-IQ3_XXS, four shards)      [required]
#   HOST        listen address                                         [localhost; the as-run value was the loopback address]
#   PORT        listen port                                            [8400]
#   ALIAS       served model name                                      [local-flash-next]
#   MARKER      file holding the epoch of the previous server start    [./last_server_start]
#   MIN_GAP_S   minimum start-to-start gap in seconds                  [900]
#   GUARD       thermal/memory guard command, must print "guard ..."   [none; skipped if unset]
# The environment sets HIP_VISIBLE_DEVICES=0,1 and does not set HSA_ENABLE_SDMA (SDMA stays at the default).
set -u
RUN_DIR=$(realpath "${1:?RUN_DIR}"); CELL=${2:?CELL}; CTX=${3:?CTX}; NP=${4:?NP}; EXTRA=${5-}
BUILD_DIR=$(realpath "${BUILD_DIR:?BUILD_DIR}"); MODEL=${MODEL:?MODEL}
HOST=${HOST:-localhost}; PORT=${PORT:-8400}; ALIAS=${ALIAS:-local-flash-next}
MARKER=$(realpath -m "${MARKER:-./last_server_start}"); MIN_GAP_S=${MIN_GAP_S:-900}
D=$RUN_DIR/$CELL; mkdir -p "$D"

export LD_LIBRARY_PATH=$BUILD_DIR:${LD_LIBRARY_PATH:-}
export HIP_VISIBLE_DEVICES=0,1

pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running"; exit 9; }
LAST=$(cat "$MARKER" 2>/dev/null || echo 0); NOW=$(date +%s)
[ $((NOW-LAST)) -ge "$MIN_GAP_S" ] || { echo "ABORT: only $((NOW-LAST)) s since previous server start"; exit 15; }
if [ -n "${GUARD:-}" ]; then
  g=$($GUARD); rc=$?; echo "$g" > "$D/guard_before.txt"
  [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL rc=$rc"; exit 10; }
fi

# State recorded at launch: system-disk read counter, memory, kernel-log clock.
cut -d' ' -f1 /proc/uptime > "$D/svm_base.txt"
awk '$3=="sda"{print $6}' /proc/diskstats > "$D/sda_base.txt"
grep -E '^(MemAvailable|Cached|MemFree)' /proc/meminfo > "$D/meminfo_at_launch.txt"

UNI=""; [ "$NP" -gt 1 ] && UNI="--kv-unified"
date +%s > "$MARKER"
date +%s.%N > "$D/launch_epoch.txt"
echo "$(date -u +%FT%TZ) launching $CELL" | tee "$D/start.time"

setsid nohup "$BUILD_DIR/llama-server" -m "$MODEL" --host "$HOST" --port "$PORT" --alias "$ALIAS" \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on \
  -c "$CTX" -np "$NP" $UNI -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --spec-type none \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 \
  -lv 4 $EXTRA > "$D/server.log" 2>&1 < /dev/null &
sleep 2
PID=$(pgrep -x llama-server | head -1); [ -n "$PID" ] || { echo "ABORT: server did not start"; exit 13; }
echo "$PID" > "$D/server.pid"; tr '\0' ' ' < "/proc/$PID/cmdline" > "$D/cmdline.txt"; echo >> "$D/cmdline.txt"
echo "pid $PID"; cat "$D/cmdline.txt"
