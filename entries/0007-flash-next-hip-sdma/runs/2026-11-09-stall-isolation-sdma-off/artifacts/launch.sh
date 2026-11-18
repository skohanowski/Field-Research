#!/bin/bash
# Parameterised copy of the launcher used for the experiments (paths became variables; BINDIR below is the build directory). Not the as-run file.
# RES (results directory), PERF_ROOT (directory holding the build and the guard) and MODEL_DIR must be set.
# usage: launch.sh EXP [-- extra server args]   env passthrough: EXTRA_ENV="HSA_ENABLE_SDMA=0"; LAZY_OFF=1 swaps "--lazy-mode on" for off
RES=${RES:?results directory}; R=${PERF_ROOT:?directory holding the build, models and guard}
EXP=${1:?}; shift; D=$RES/$EXP/AXS; mkdir -p $D
BINDIR=$R/llama.cpp-quality/build/bin; BIN=$BINDIR/llama-server
MODEL=$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf
LAZY=on; [ "${LAZY_OFF:-0}" = 1 ] && LAZY=off
CMD=("$BIN" -m "$MODEL" --alias local-flash-next-iq3 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode $LAZY --load-mode none --spec-type none
 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja
 --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4)
pgrep -x llama-server >/dev/null && { echo "ABORT: llama-server running"; exit 9; }
L1=$(cat $R/arms/LAST_START 2>/dev/null || echo 0); L2=$(cat $R/flashnext/LAST_START_C2 2>/dev/null || echo 0); L3=$(cat $RES/LAST_LAUNCH 2>/dev/null || echo 0)
LAST=$L1; [ $L2 -gt $LAST ] && LAST=$L2; [ $L3 -gt $LAST ] && LAST=$L3; NOW=$(date +%s)
[ $((NOW-LAST)) -ge 900 ] || { echo "ABORT: only $((NOW-LAST)) s since last start (need 900)"; exit 15; }
g=$($R/vllm/guard.sh); rc=$?; echo "$g" > $D/guard_before.txt; echo "$g"; [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL"; exit 10; }
free -k | awk '/Mem:/{print "avail_kb",$7}' ; grep MemAvailable /proc/meminfo > $D/meminfo_at_launch.txt
date +%s > $RES/LAST_LAUNCH; date +%s.%N > $D/launch_epoch.txt; echo "$(date -u +%FT%TZ) launching $EXP" | tee $D/start.time
printf '%s\n' "EXTRA_ENV=${EXTRA_ENV:-none}" "$(printf '%q ' "${CMD[@]}" "$@")" > $D/argv_launched.txt
setsid nohup env HIP_VISIBLE_DEVICES=0,1 LD_LIBRARY_PATH=$BINDIR ${EXTRA_ENV:-} "${CMD[@]}" "$@" > $D/server.log 2>&1 < /dev/null &
sleep 2
PID=$(pgrep -x llama-server | head -1); [ -n "$PID" ] || { echo "ABORT: server did not start"; exit 13; }
tr '\0' ' ' < /proc/$PID/cmdline | grep -qF -- "$MODEL" || { echo "pid $PID cmdline mismatch"; exit 13; }
echo $PID > $D/server.pid; tr '\0' ' ' < /proc/$PID/cmdline > $D/cmdline.txt; echo >> $D/cmdline.txt
tr '\0' '\n' < /proc/$PID/environ | grep -E '^(HIP_VISIBLE_DEVICES|HSA_)' > $D/env_seen.txt
echo "pid $PID"
