#!/usr/bin/env bash
# Fail-closed guard run before each server start and before each benchmark seed.
# Prints "guard mem=<GiB>G margin=<C>C <UTC time>" and exits 0, or prints ABORT/AMDERR and exits 1 when
#   - the thermal publisher is unreachable, empty, ok != true, lists missing_gpus, or has no gpus;
#   - the smallest margin (critical limit minus current temperature, over every sensor) is below MIN_MARGIN_C;
#   - MemAvailable is below MIN_MEM_GIB;
#   - dmesg cannot be read, or its last 40 lines contain an amdgpu ring/reset/lost message.
#
# The thermal publisher is a local HTTP service (not part of this repository). Expected reply:
#   {"ok": true, "missing_gpus": [], "gpus": [{"temps_c": {"junction": 40.0}, "limits_c": {"junction": {"crit": 110.0}}}]}
# The margin of a sensor is limits_c[<sensor>]["crit"] minus temps_c[<sensor>].
#
# Environment variables (defaults in brackets):
#   THERMAL_URL   publisher endpoint                 [http://localhost:9310/temps]
#   MIN_MARGIN_C  minimum thermal margin, degrees C  [15]
#   MIN_MEM_GIB   minimum MemAvailable, GiB          [6]
#   DMESG_CMD     command printing kernel messages   [sudo -n dmesg -T]
set -u
THERMAL_URL="${THERMAL_URL:-http://localhost:9310/temps}"
MIN_MARGIN_C="${MIN_MARGIN_C:-15}"; MIN_MEM_GIB="${MIN_MEM_GIB:-6}"; DMESG_CMD="${DMESG_CMD:-sudo -n dmesg -T}"
m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
resp=$(curl -s --max-time 10 "$THERMAL_URL")
[ -n "$resp" ] || { echo "ABORT: empty/no response from thermal publisher"; exit 1; }
t=$(printf '%s' "$resp" | python3 -I -c "
import json,sys
try: d=json.load(sys.stdin)
except Exception: sys.exit(3)
if d.get('ok') is not True or d.get('missing_gpus') or not d.get('gpus'): sys.exit(4)
print(min(l['crit']-g['temps_c'][k] for g in d['gpus'] for k,l in g['limits_c'].items() if k in g['temps_c']))") \
  || { echo "ABORT: thermal publisher reply invalid, ok != true, missing_gpus, or no gpus"; exit 1; }
[ -n "$t" ] || { echo "ABORT: no thermal margin computed"; exit 1; }
echo "guard mem=${m}G margin=${t}C $(date -u +%T)"
if [ -z "$m" ] || [ "$m" -lt "$MIN_MEM_GIB" ] || [ "${t%.*}" -lt "$MIN_MARGIN_C" ]; then echo ABORT; exit 1; fi
dm=$($DMESG_CMD 2>/dev/null); drc=$?
[ "$drc" -eq 0 ] || { echo "ABORT dmesg unavailable"; exit 1; }
if printf '%s\n' "$dm" | tail -40 | grep -iE 'amdgpu.*(ring|reset|lost)'; then echo AMDERR; exit 1; fi
