#!/bin/bash
# sampler.sh OUT RUNDIR ENGINE TARGET -- copy of flashnext/monitor_c3.sh, every 30 s until the server is gone. Pure reads (plus sudo -n dmesg / amd-smi as the original).
# Each sample line carries gtt_mb_sysfs="<MiB card0> <MiB card1>" (mem_info_gtt_used, "unavailable" if unreadable) for the memory record (classify_run.sh); vram_mb_sysfs likewise.
# ENGINE=llama: TARGET = server pid, health at :8400/health.  ENGINE=vllm: TARGET = container name, health at :8300/v1/models.
OUT=${1:?}; D=${2:?}; ENGINE=${3:?}; TARGET=${4:?}
BASE=$(cat "$D/svm_base.txt"); SDA0=$(cat "$D/sda_base.txt"); LAST=$BASE; LE=$(cat "$D/launch_epoch.txt")
: > "$D/svm_ts.txt"; : > "$D/dmesg_other_since_launch.txt"
exec >> "$OUT" 2>&1
alive(){ if [ "$ENGINE" = llama ]; then kill -0 "$TARGET" 2>/dev/null; else docker ps --format '{{.Names}}' 2>/dev/null | grep -qx "$TARGET"; fi; }
while alive && [ ! -e "$D/stopping" ]; do
  T=$D/.dm.$$; sudo -n dmesg > $T 2>/dev/null || echo "dmesg unavailable" > "$D/dmesg_unavailable.txt"
  awk -F'[][]' -v L=$LAST '/SVM mapping failed/ {x=$2; gsub(/ /,"",x); if (x+0>L) printf "%.6f\n", x}' $T >> $D/svm_ts.txt
  awk -F'[][]' -v L=$LAST '!/SVM mapping failed/ {x=$2; gsub(/ /,"",x); if (x+0>L) print}' $T >> $D/dmesg_other_since_launch.txt
  NL=$(awk -F'[][]' '{x=$2; gsub(/ /,"",x); if (x+0>m) m=x+0} END{printf "%.6f", m}' $T); [ -n "$NL" ] && [ "$NL" != "0.000000" ] && LAST=$NL
  rm -f $T
  if [ "$ENGINE" = llama ]; then
    H=$(curl -s -o /dev/null -m 3 -w %{http_code} localhost:8400/health)
    RSS=$(awk '/VmRSS/{print $2}' /proc/$TARGET/status 2>/dev/null)
  else
    H=$(curl -s -o /dev/null -m 3 -w %{http_code} localhost:8300/v1/models); RSS=na
  fi
  MA=$(awk '/^MemAvailable/{print $2}' /proc/meminfo)
  echo "t=$(date -u +%T) el_s=$(awk -v n=$(date +%s.%N) -v l=$LE 'BEGIN{printf "%.0f", n-l}') health=$H rss_kb=$RSS memavail_kb=$MA vram_mb_sysfs=\"$(/bin/bash -c 'source $SIDECAR_RUN_DIR/common.sh; gpu_vram_mb')\" gtt_mb_sysfs=\"$(/bin/bash -c 'source $SIDECAR_RUN_DIR/common.sh; gpu_gtt_mb')\" power_w=\"$(/bin/bash -c 'source $SIDECAR_RUN_DIR/common.sh; gpu_power_w')\""
  sleep 30
done
