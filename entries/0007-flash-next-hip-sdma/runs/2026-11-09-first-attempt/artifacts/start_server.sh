#!/usr/bin/env bash
# Parameterised copy of the launcher path used for this run and for the second attempt (arm "AXS"). Written from the launcher
# text, not the as-run file. The as-run launcher also supported two other arms and a sampler; those parts are left out.
# Usage: start_server.sh RUN_DIR [--dry-run]
# Environment variables (defaults in brackets):
#   LLAMA_HIP_SRC   llama.cpp checkout with the HIP build in build/bin        [required]
#   MODEL_DIR       directory holding Qwen3.8-Flash-Next-UD-IQ3_XXS-0000N-of-00004.gguf   [required]
#   HOST, PORT      bind address and port                                      [0.0.0.0, 8400]
#   MARKER          file holding the epoch of the previous server start       [./LAST_START]
#   MIN_START_INTERVAL_S  minimum start-to-start gap                          [900]
#   GUARD_CMD       command printing "guard ..." and exiting 0 when safe        [none: skipped]
# HSA_ENABLE_SDMA is deliberately not set: the runtime default applies (SDMA on). The as-run launcher recorded only
# HIP_VISIBLE_DEVICES from the process environment.
set -u
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
RUN_DIR=${POS[0]:?RUN_DIR}
LLAMA_HIP_SRC=${LLAMA_HIP_SRC:?}; MODEL_DIR=${MODEL_DIR:?}
HOST=${HOST:-0.0.0.0}; PORT=${PORT:-8400}; MARKER=${MARKER:-./LAST_START}; MIN_START_INTERVAL_S=${MIN_START_INTERVAL_S:-900}
BIN="$LLAMA_HIP_SRC/build/bin/llama-server"
MODEL="$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf"
D="$RUN_DIR/AXS"
COMMON=(--host "$HOST" --port "$PORT" -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on
        --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja
        --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4)
FLASH=(-ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none)
CMD=("$BIN" -m "$MODEL" --alias local-flash-next-iq3 "${FLASH[@]}" "${COMMON[@]}")
if [ $DRY = 1 ]; then
  printf 'HIP_VISIBLE_DEVICES=0,1 LD_LIBRARY_PATH=%q ' "$LLAMA_HIP_SRC/build/bin"; printf '%q ' "${CMD[@]}"; echo; exit 0
fi
[ -x "$BIN" ] || { echo "ABORT: binary missing: $BIN"; exit 2; }
pgrep -x llama-server >/dev/null && { echo "ABORT: a llama-server is already running"; exit 9; }
mkdir -p "$D"
LAST=$(cat "$MARKER" 2>/dev/null || echo 0); NOW=$(date +%s)
[ $((NOW-LAST)) -ge "$MIN_START_INTERVAL_S" ] || { echo "ABORT: only $((NOW-LAST)) s since the previous server start"; exit 15; }
if [ -n "${GUARD_CMD:-}" ]; then
  g=$($GUARD_CMD); rc=$?; echo "$g" > "$D/guard_before.txt"; echo "$g"
  [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL rc=$rc"; exit 10; }
fi
cut -d' ' -f1 /proc/uptime > "$D/svm_base.txt"
awk '$3=="sda"{print $6}' /proc/diskstats > "$D/sda_base.txt"          # disk device name is host specific
grep -E '^(MemAvailable|Cached|MemFree)' /proc/meminfo > "$D/meminfo_at_launch.txt"
{
  echo "binary=$BIN sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"
  echo "model=$MODEL"
  for f in "$MODEL_DIR"/*.gguf; do echo "model_file $(stat -c '%s bytes mtime=%y' "$f") $f"; done
} > "$D/invariants.txt"
date +%s > "$MARKER"
date +%s.%N > "$D/launch_epoch.txt"
echo "$(date -u +%FT%TZ) launching AXS" | tee "$D/start.time"
export HIP_VISIBLE_DEVICES=0,1
export LD_LIBRARY_PATH="$LLAMA_HIP_SRC/build/bin${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
setsid nohup "${CMD[@]}" > "$D/server.log" 2>&1 < /dev/null &
sleep 2
PID=$(pgrep -x llama-server | head -1); [ -n "$PID" ] || { echo "ABORT: server did not start"; exit 13; }
echo "$PID" > "$D/server.pid"; tr '\0' ' ' < /proc/$PID/cmdline > "$D/cmdline.txt"; echo >> "$D/cmdline.txt"
echo "pid $PID"; cat "$D/cmdline.txt"
