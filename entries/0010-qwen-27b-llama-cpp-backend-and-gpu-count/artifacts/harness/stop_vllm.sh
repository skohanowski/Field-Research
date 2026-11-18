#!/bin/bash
# stop_vllm.sh RUNDIR [--dry-run] -- stop the vLLM container the way vllm/phaseA.sh restore() does: `sudo -n docker stop vllm-v031` then `sudo -n docker rm -f vllm-v031`.
# Serialised and idempotent (flock). 0 stopped and idle (or nothing to stop); 30 container still listed; 32 GPUs not idle. Saves docker logs to $D/server.log BEFORE removal.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
D=${POS[0]:?usage: stop_vllm.sh RUNDIR [--dry-run]}
if [ $DRY = 1 ]; then
  echo "[dry-run] touch $D/stopping; flock; if container.id absent => nothing to stop (exit 0); docker logs $VLLM_CONT > $D/server.log; sudo -n docker stop $VLLM_CONT; sudo -n docker rm -f $VLLM_CONT"
  echo "[dry-run] abort(30) if $VLLM_CONT still in docker ps; sleep 20; record vram + publisher power -> $D/after_kill.txt; require every GPU < $POWER_IDLE_W W (exit 32); guard -> $D/guard_after.txt"
  exit 0
fi
[ -d "$D" ] || { echo "no run folder $D"; exit 2; }
touch "$D/stopping"
exec 8>"$D/.stop.lock"; flock 8
[ -f "$D/container.id" ] || { echo "no container.id in $D: nothing to stop"; exit 0; }
{ docker logs $VLLM_CONT 2>&1 || sudo -n docker logs $VLLM_CONT 2>&1; } > "$D/server.log.tmp" && mv -f "$D/server.log.tmp" "$D/server.log"
"$SNAP_SH" "$D/thermal.log" "pre-stop" >/dev/null
sudo -n docker stop $VLLM_CONT >> "$D/stop.out" 2>&1
sudo -n docker rm -f $VLLM_CONT >> "$D/stop.out" 2>&1
dk_ps | awk '{print $1}' | grep -qx "$VLLM_CONT" && { echo "STILL LISTED"; exit 30; }
pgrep -f 'vllm serve|vllm\.entrypoints' >/dev/null && { echo "vLLM process still present on host"; exit 30; }
[ -f "$D/stopped.time" ] || echo "$(ts) container gone" > "$D/stopped.time"
sleep 20
{ echo "vram_mb_sysfs=$(gpu_vram_mb) power_w_publisher=$(gpu_power_w)"; echo "vram.sh(amd-smi): $(timeout 60 "$VRAM_SH" 2>&1 | tail -1)"; } | tee "$D/after_kill.txt"
gpus_idle; irc=$?
[ $irc = 1 ] && { echo "GPU POWER NOT < $POWER_IDLE_W W"; exit 32; }
[ $irc = 2 ] && echo "power check unavailable (publisher unreadable): recorded, continuing" | tee -a "$D/after_kill.txt"
"$GUARD" | tee "$D/guard_after.txt"; "$SNAP_SH" "$D/thermal.log" "after stop"
exit 0
