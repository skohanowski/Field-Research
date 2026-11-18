#!/bin/bash
# guard_on.sh -- copy of $PERF_WORK/vllm/guard.sh (thermal/memory/amdgpu guard). Fail-closed on the publisher, margin < 15 C and MemAvailable < 6 G.
# Changes vs the original, both owner-approved for this night:
#  1) if `sudo -n dmesg` fails, the guard prints dmesg=unavailable and CONTINUES (the original aborts). Everything else stays fail-closed.
#  2) if GUARD_SINCE_UPTIME is set (seconds since boot, as in the dmesg [ts] column), only dmesg lines at or after it are checked for
#     amdgpu ring/reset/lost; unset keeps the original "last 40 lines" rule.
m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
resp=$(curl -s --max-time 10 localhost:9310/temps)
[ -n "$resp" ] || { echo "ABORT: empty/no response from thermal publisher :9310"; exit 1; }
t=$(printf '%s' "$resp" | python3 -c "
import json,sys
try: d=json.load(sys.stdin)
except Exception as e: sys.exit(3)
if d.get('ok') is not True or d.get('missing_gpus') or not d.get('gpus'): sys.exit(4)
print(min(l['crit']-g['temps_c'][k] for g in d['gpus'] for k,l in g['limits_c'].items() if k in g['temps_c']))") \
  || { echo "ABORT: thermal publisher reply invalid / ok!=true / missing_gpus / no gpus"; exit 1; }
[ -n "$t" ] || { echo "ABORT: no thermal margin computed"; exit 1; }
dm=$(sudo -n dmesg 2>/dev/null); drc=$?
if [ "$drc" -eq 0 ]; then DMS=ok; else DMS=unavailable; fi
echo "guard mem=${m}G margin=${t}C $(date -u +%T) dmesg=$DMS"
if [ -z "$m" ] || [ "$m" -lt 6 ] || [ "${t%.*}" -lt 15 ]; then echo ABORT; exit 1; fi
if [ "$DMS" = ok ]; then
  if [ -n "${GUARD_SINCE_UPTIME:-}" ]; then
    hit=$(printf '%s\n' "$dm" | awk -F'[][]' -v L="$GUARD_SINCE_UPTIME" '{x=$2; gsub(/ /,"",x)} x+0>=L+0 && tolower($0) ~ /amdgpu.*(ring|reset|lost)/' | head -3)
  else
    hit=$(printf '%s\n' "$dm" | tail -40 | grep -iE 'amdgpu.*(ring|reset|lost)')
  fi
  if [ -n "$hit" ]; then echo "$hit"; echo AMDERR; exit 1; fi
fi
exit 0
