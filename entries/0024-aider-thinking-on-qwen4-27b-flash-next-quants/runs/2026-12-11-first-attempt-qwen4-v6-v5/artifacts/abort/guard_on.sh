#!/bin/bash
# guard_on.sh -- copy of fn-mtp-sidecar-20261118/guard_on.sh (itself a copy of $HOME/perf-work/vllm/guard.sh): thermal / memory / amdgpu guard. Fail-closed on the publisher, margin < 15 C and MemAvailable < 6 G.
# Carried over from the 2026-11-18 copy (owner-approved): if the kernel log cannot be read the guard prints dmesg=unavailable and CONTINUES; everything else stays fail-closed.
# F2 change (2026-11-18 incident, see PLAN.md section 3): the 18 November guard compared dmesg stamps with an uptime-based baseline (GUARD_SINCE_UPTIME). dmesg stamps are on the kernel clock, which lags /proc/uptime
#   by ~15 s on this guest, so an event could be missed (up to the first ~15 s after launch) and times were misread by that amount. Now:
#   GUARD_KMSG_BASE=<run folder>/kmsg_base.txt (written by `kernel_events.sh base`, baseline in the dmesg clock) selects the lines to check; set but file missing => ABORT (fail closed);
#   unset => the original "last 40 lines" rule. The event rule is in kev.py (original amdgpu.*(ring|reset|lost) minus boot-time "uses VM inv eng" lines, plus wedged / timedout / page fault / device lost / ring ... timeout).
KEV=$(dirname "$(readlink -f "$0")")/kernel_events.sh
m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
resp=$(curl -s --max-time 10 localhost:9310/temps)
[ -n "$resp" ] || { echo "ABORT: empty/no response from thermal publisher :9310"; exit 1; }
t=$(printf '%s' "$resp" | python3 -I -c "
import json,sys
try: d=json.load(sys.stdin)
except Exception as e: sys.exit(3)
if d.get('ok') is not True or d.get('missing_gpus') or not d.get('gpus'): sys.exit(4)
print(min(l['crit']-g['temps_c'][k] for g in d['gpus'] for k,l in g['limits_c'].items() if k in g['temps_c']))") \
  || { echo "ABORT: thermal publisher reply invalid / ok!=true / missing_gpus / no gpus"; exit 1; }
[ -n "$t" ] || { echo "ABORT: no thermal margin computed"; exit 1; }
if [ -n "${GUARD_KMSG_BASE:-}" ]; then
  [ -f "$GUARD_KMSG_BASE" ] || { echo "ABORT: GUARD_KMSG_BASE=$GUARD_KMSG_BASE does not exist (fail closed)"; exit 1; }
  hit=$("$KEV" scan "$GUARD_KMSG_BASE" 2>/dev/null); krc=$?   # stderr dropped: a diagnostic line must never precede the "guard ..." line the callers require
else
  hit=$("$KEV" scan - 2>/dev/null); krc=$?
fi
if [ "$krc" -eq 0 ]; then DMS=ok; else DMS=unavailable; hit=""; fi
echo "guard mem=${m}G margin=${t}C $(date -u +%T) dmesg=$DMS"
if [ -z "$m" ] || [ "$m" -lt 6 ] || [ "${t%.*}" -lt 15 ]; then echo ABORT; exit 1; fi
if [ "$DMS" = ok ] && [ -n "$hit" ]; then printf '%s\n' "$hit" | head -3; echo AMDERR; exit 1; fi
exit 0
