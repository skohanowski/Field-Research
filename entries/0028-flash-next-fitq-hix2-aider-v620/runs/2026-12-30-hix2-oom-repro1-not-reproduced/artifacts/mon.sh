#!/bin/bash
# prints one status line
for h in /sys/class/hwmon/hwmon*; do printf "j=%s " $(( $(cat $h/temp2_input)/1000 )); done
for c in /sys/class/drm/card*/device/mem_info_vram_used; do printf "vram=%s " $(( $(cat $c)/1048576 )); done
grep MemAvailable /proc/meminfo | awk '{printf "avail_gb=%.1f ", $2/1048576}'
echo "amdgpu_k=$(journalctl -k --since '-70sec' 2>/dev/null | grep -ci -E 'amdgpu.*(error|fault|reset|timeout|hang)|ring.*timeout|VM_L2|GPU reset')"
