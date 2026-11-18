#!/bin/bash
# poll_vllm.sh RUNDIR MAXWAIT_S [--dry-run]  -- copy of vllm2/poll-ready.sh: container name vllm-v031 (the original is hard-coded to vllm-fn), alias local-qwen-3.8-27b, ONE call polls up to MAXWAIT_S (plan: 1500).
# Exit: 0 ready (/v1/models lists the alias); 1 container died; 2 host RAM < 2 GB (container stopped via stop_vllm.sh); 3 not ready at MAXWAIT_S (caller stops it).
# Changes: no `docker kill`; the low-RAM stop uses stop_vllm.sh (docker stop/rm -f, as vllm/phaseA.sh restore). Thermal/amd-smi snapshot every ~30 s to thermal.log; docker logs saved at the end.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
D=${POS[0]:?usage: poll_vllm.sh RUNDIR MAXWAIT [--dry-run]}; MAXW=${POS[1]:?}
if [ $DRY = 1 ]; then
  echo "[dry-run] poll every 5 s up to $MAXW s: MemAvailable < 2048 MB -> $ON/stop_vllm.sh $D, exit 2; curl localhost:$VLLM_PORT/v1/models must contain $VLLM_ALIAS -> exit 0; container $VLLM_CONT absent from docker ps -> exit 1; expiry -> exit 3"
  echo "[dry-run] every ~30 s: snap.sh $D/thermal.log ; at the end: docker logs $VLLM_CONT > $D/docker_boot.log"
  exit 0
fi
end=$((SECONDS+MAXW)); rc=3; nextsnap=0
while [ $SECONDS -lt $end ]; do
  if [ $SECONDS -ge $nextsnap ]; then "$SNAP_SH" "$D/thermal.log" "vllm boot poll" >/dev/null 2>&1; nextsnap=$((SECONDS+30)); fi
  m=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  if [ "$m" -lt 2048 ]; then echo "HOST_RAM_ABORT MemAvailable=${m}MB $(date -u +%T)"; "$ON/stop_vllm.sh" "$D" >/dev/null 2>&1; rc=2; break; fi
  if curl -s -m 3 localhost:$VLLM_PORT/v1/models | grep -q "$VLLM_ALIAS"; then echo "READY $(date -u +%T)"; echo "$(ts) healthy after $(awk -v n=$(date +%s.%N) -v l=$(cat $D/launch_epoch.txt) 'BEGIN{printf "%.0f", n-l}') s" > "$D/healthy.time"; curl -s -m 5 localhost:$VLLM_PORT/v1/models > "$D/models.json"; rc=0; break; fi
  dk_ps | awk '{print $1}' | grep -qx "$VLLM_CONT" || { echo "CONTAINER_DIED $(date -u +%T)"; rc=1; break; }
  [ -e "$D/ABORT" ] && { echo "ABORT file present"; rc=1; break; }
  sleep 5
done
{ docker logs $VLLM_CONT 2>&1 || sudo -n docker logs $VLLM_CONT 2>&1; } > "$D/docker_boot.log"
echo "rc=$rc MemAvail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)MB t=$(date -u +%T)"; exit $rc
