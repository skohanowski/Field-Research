#!/usr/bin/env bash
# eccoff_run.sh PHASE D PCI -- one card, noclobber (copy of rerun-sequential/seq_run.sh minus the superseded 13:30Z clock check)
set -u -C
R=<evidence>/memtest-ecc-off
M=<memtest>
PH=$1; D=$2; p=$3
ALL=(0000:01:00.0 0000:02:00.0)
SYS=$R/${PH}_${p}_sysfs.txt; LOG=$R/${PH}_${p}_memtest.log; PROC=$R/${PH}_${p}_fdinfo.txt
RUN=$R/run_${PH}_${p}
if pgrep -x memtest_vulkan >/dev/null; then echo "memtest already running" >&2; exit 3; fi
: > "$SYS"; : > "$PROC"; : > "$LOG"
mkdir "$RUN"
ssample() { local q; for q in "${ALL[@]}"; do echo "$(date -u +%T) $1 $q vram_used=$(cat /sys/bus/pci/devices/$q/mem_info_vram_used) busy=$(cat /sys/bus/pci/devices/$q/gpu_busy_percent)" >> "$SYS"; done; }
echo "start $(date -u +%FT%TZ) phase=$PH D=$D card=$p" >> "$SYS"
ssample baseline
START=$(date +%s)
tag="pci-0000_${p:5:2}_00_0"
( cd "$RUN" && exec env -u NODEVICE_SELECT DRI_PRIME="$tag!" DRI_PRIME_DEBUG=1 VK_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json timeout -s INT -k 30 "$D" "$M/memtest_vulkan" </dev/null >> "$LOG" 2>&1 ) &
TP=$!
proc_sample() {
  local P="" W q
  for q in $(pgrep -x memtest_vulkan); do
    [ "$(readlink /proc/$q/cwd 2>/dev/null)" = "$RUN" ] && [ "$(tr '\0' ' ' < /proc/$q/cmdline 2>/dev/null)" = "$M/memtest_vulkan " ] && P=$q; done
  { echo "--- $(date -u +%T) $1 card=$p P=${P:-none}"
    if [ -n "$P" ]; then
      W=$(pgrep -x -P "$P" memtest_vulkan | tr '\n' ' '); echo "W_candidates=[$W]"
      echo "P_exe=$(readlink /proc/$P/exe)"
      if [ "$(echo $W | wc -w)" = 1 ]; then echo "W_exe=$(readlink /proc/${W% }/exe)"; echo "W_cmdline=$(tr '\0' ' ' < /proc/${W% }/cmdline)"; echo "W_fdinfo:"; grep -H -E 'drm-pdev|drm-memory-vram' /proc/${W% }/fdinfo/* 2>&1 | sed 's#/proc/[0-9]*/fdinfo/##'; fi
      echo "P_fdinfo:"; grep -H -E 'drm-pdev|drm-memory-vram' /proc/$P/fdinfo/* 2>&1 | sed 's#/proc/[0-9]*/fdinfo/##'
    fi; } >> "$PROC"
}
i=0
while kill -0 $TP 2>/dev/null; do
  el=$(( $(date +%s) - START ))
  if [ "$D" -le 60 ]; then
    if { [ $el -ge 10 ] && [ $i -eq 0 ]; } || { [ $el -ge 20 ] && [ $i -eq 1 ]; }; then ssample "t=${el}s"; proc_sample "t=${el}s"; i=$((i+1)); fi
    sleep 1
  else
    if [ $el -ge $((10 + i*30)) ]; then ssample "t=${el}s"; proc_sample "t=${el}s"; i=$((i+1)); fi
    sleep 2
  fi
done
wait $TP; echo "timeout_rc=$?" >> "$SYS"
ssample end
echo "end $(date -u +%FT%TZ)" >> "$SYS"
