#!/bin/bash
# stop_llama.sh RUNDIR [--dry-run] -- copy of arms/stop_arm.sh: kill ONLY the recorded pid (TERM, 90 s, then KILL), confirm gone, GPUs idle, guard snapshot.
# Idempotent and serialised (flock): the watchdog and the run script's exit trap may both call it. 0 = stopped and idle (or nothing to stop); 30 still alive; 31 another llama-server present; 32 GPUs not idle.
# Changes: run folder is $D itself; creates $D/stopping (tells sampler/watchdog this is deliberate); GPU idle uses publisher power_w (no sudo), vram.sh(amd-smi) recorded best effort;
# an unreadable power value is recorded as unavailable and does not fail the stop.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
D=${POS[0]:?usage: stop_llama.sh RUNDIR [--dry-run]}
if [ $DRY = 1 ]; then
  echo "[dry-run] touch $D/stopping; flock $D/.stop.lock; PID=\$(cat $D/server.pid) (absent => nothing to stop, exit 0)"
  echo "[dry-run] snap.sh $D/thermal.log 'pre-kill'; kill -TERM PID (wait <=90 s, then kill -KILL PID only if it ignored TERM; only if /proc/PID/cmdline contains llama-server)"
  echo "[dry-run] abort(31) if another llama-server still present; sleep 20; record vram (sysfs + vram.sh) + publisher power -> $D/after_kill.txt; require every GPU < $POWER_IDLE_W W (exit 32); guard -> $D/guard_after.txt; snap.sh 'after kill'"
  exit 0
fi
[ -d "$D" ] || { echo "no run folder $D"; exit 2; }
touch "$D/stopping"
exec 8>"$D/.stop.lock"; flock 8
[ -f "$D/server.pid" ] || { echo "no server.pid in $D: nothing to stop"; exit 0; }
PID=$(cat "$D/server.pid"); case "$PID" in ''|*[!0-9]*) echo "bad pid '$PID'"; exit 2;; esac
if kill -0 $PID 2>/dev/null; then
  tr '\0' ' ' < /proc/$PID/cmdline 2>/dev/null | grep -q llama-server || { echo "pid $PID is not a llama-server; refusing to kill"; exit 2; }
  "$SNAP_SH" "$D/thermal.log" "pre-kill" >/dev/null
  kill -TERM $PID 2>/dev/null; for i in $(seq 1 90); do kill -0 $PID 2>/dev/null || break; sleep 1; done
  kill -0 $PID 2>/dev/null && { echo "pid $PID ignored TERM; KILL"; kill -KILL $PID; sleep 3; }
  kill -0 $PID 2>/dev/null && { echo "STILL ALIVE"; exit 30; }
fi
pgrep -x llama-server >/dev/null && { echo "another llama-server process present"; exit 31; }
[ -f "$D/stopped.time" ] || echo "$(ts) server gone" > "$D/stopped.time"
sleep 20
{ echo "vram_mb_sysfs=$(gpu_vram_mb) power_w_publisher=$(gpu_power_w)"; echo "vram.sh(amd-smi): $(timeout 60 "$VRAM_SH" 2>&1 | tail -1)"; } | tee "$D/after_kill.txt"
gpus_idle; irc=$?
[ $irc = 1 ] && { echo "GPU POWER NOT < $POWER_IDLE_W W"; exit 32; }
[ $irc = 2 ] && echo "power check unavailable (publisher unreadable): recorded, continuing" | tee -a "$D/after_kill.txt"
"$GUARD" | tee "$D/guard_after.txt"; "$SNAP_SH" "$D/thermal.log" "after kill"
exit 0
