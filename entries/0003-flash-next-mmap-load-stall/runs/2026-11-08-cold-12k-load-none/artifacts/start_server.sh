#!/usr/bin/env bash
# Parameterised copy of the launcher of this run. It is written from the launcher text, not the as-run file.
# Usage: start_server.sh RUN_DIR CELL CTX NP "EXTRA FLAGS" [--dry-run]
#   RUN_DIR  output directory; CELL subfolder name; CTX total context; NP slots; EXTRA appended to the server flags.
#   This run: CELL=L0_none CTX=32768 NP=1 EXTRA="--load-mode none".
# Environment variables (defaults in brackets):
#   LLAMA_HIP_SRC   llama.cpp checkout with the HIP build in build/bin        [required]
#   MODEL           path of the first model shard (…-00001-of-00004.gguf)     [required]
#   HOST, PORT, ALIAS  bind address, port, served alias                       [localhost, 8400, local-flash-next]
#   MARKER          file holding the epoch of the previous server start       [./LAST_START]
#   MIN_START_INTERVAL_S  minimum start-to-start gap                          [900]
#   GUARD_CMD       command printing "guard ..." and exiting 0 when safe        [none: skipped]
# HSA_ENABLE_SDMA is deliberately not set: the runtime default applies (SDMA on).
set -u
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
RUN_DIR=${POS[0]:?RUN_DIR}; CELL=${POS[1]:?CELL}; CTX=${POS[2]:?CTX}; NP=${POS[3]:?NP}; EXTRA=${POS[4]-}
LLAMA_HIP_SRC=${LLAMA_HIP_SRC:?}; MODEL=${MODEL:?}
HOST=${HOST:-localhost}; PORT=${PORT:-8400}; ALIAS=${ALIAS:-local-flash-next}
MARKER=${MARKER:-./LAST_START}; MIN_START_INTERVAL_S=${MIN_START_INTERVAL_S:-900}
BIN="$LLAMA_HIP_SRC/build/bin/llama-server"
D="$RUN_DIR/$CELL"
UNI=""; [ "$NP" -gt 1 ] && UNI="--kv-unified"
CMD=("$BIN" -m "$MODEL" --host "$HOST" --port "$PORT" --alias "$ALIAS"
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on
  -c "$CTX" -np "$NP" $UNI -b 4096 -ub 1024 -t 8 -tb 8
  -ctk q8_0 -ctv q8_0 -fa on --spec-type none
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0
  -lv 4 $EXTRA)
if [ $DRY = 1 ]; then
  printf 'HIP_VISIBLE_DEVICES=0,1 LD_LIBRARY_PATH=%q ' "$LLAMA_HIP_SRC/build/bin"; printf '%q ' "${CMD[@]}"; echo; exit 0
fi
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running"; exit 9; }
LAST=$(cat "$MARKER" 2>/dev/null || echo 0); NOW=$(date +%s)
[ $((NOW-LAST)) -ge "$MIN_START_INTERVAL_S" ] || { echo "ABORT: only $((NOW-LAST)) s since the previous server start"; exit 15; }
mkdir -p "$D"
if [ -n "${GUARD_CMD:-}" ]; then
  g=$($GUARD_CMD); rc=$?; echo "$g" > "$D/guard_before.txt"; echo "$g"
  [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL rc=$rc"; exit 10; }
fi
cut -d' ' -f1 /proc/uptime > "$D/svm_base.txt"
awk '$3=="sda"{print $6}' /proc/diskstats > "$D/sda_base.txt"          # sectors read at launch (disk device name is host specific)
grep -E '^(MemAvailable|Cached|MemFree)' /proc/meminfo > "$D/meminfo_at_launch.txt"
date +%s > "$MARKER"
date +%s.%N > "$D/launch_epoch.txt"
echo "$(date -u +%FT%TZ) launching $CELL" | tee "$D/start.time"
export HIP_VISIBLE_DEVICES=0,1
export LD_LIBRARY_PATH="$LLAMA_HIP_SRC/build/bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
setsid nohup "${CMD[@]}" > "$D/server.log" 2>&1 < /dev/null &
sleep 2
PID=$(pgrep -x llama-server | head -1); [ -n "$PID" ] || { echo "ABORT: server did not start"; exit 13; }
echo "$PID" > "$D/server.pid"; tr '\0' ' ' < /proc/$PID/cmdline > "$D/cmdline.txt"; echo >> "$D/cmdline.txt"
echo "pid $PID"; cat "$D/cmdline.txt"
