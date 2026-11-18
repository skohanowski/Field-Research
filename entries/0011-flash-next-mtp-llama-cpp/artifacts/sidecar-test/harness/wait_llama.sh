#!/bin/bash
# wait_llama.sh RUNDIR MAXWAIT_S [--dry-run]   polls /health every 10 s (3 s after 19 min). Copy of arms/wait_arm.sh.
# exit 0 healthy (props.json + invariants appended); 11 still loading (call again); 14 server died; 17 not healthy at 1200 s OR no server.log growth for LOAD_STALL_S;
# 18 amdgpu ring/reset/lost line since launch; 19 MemAvailable < 4 GB; 20 thermal margin < 15 C or publisher invalid; 21 healthy but /props invariant mismatch
# (n_ctx per slot != 49152, total_slots != 4, alias != the one in alias.txt, temperature != 0).
# Changes vs wait_arm.sh: alias read from $D/alias.txt (any alias), run folder is $D itself, `sudo -n dmesg` failing is recorded as unavailable (not fatal), log-stall exit added.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
D=${POS[0]:?usage: wait_llama.sh RUNDIR MAXWAIT [--dry-run]}; MAXW=${POS[1]:?}
if [ $DRY = 1 ]; then
  echo "[dry-run] poll: curl -s -o /dev/null -m 3 -w %{http_code} localhost:$LLAMA_PORT/health every 10 s for up to $MAXW s (state in $D: server.pid svm_base.txt launch_epoch.txt alias.txt)"
  echo "[dry-run] each poll: kill -0 PID (exit 14); sudo -n dmesg since launch for amdgpu ring/reset/lost (exit 18; unavailable => recorded, continue); MemAvailable < 4 GB (exit 19); thermal margin < 15 (exit 20); el >= 1200 s (exit 17); server.log size unchanged for $LOAD_STALL_S s (exit 17)"
  echo "[dry-run] on healthy: curl -s localhost:$LLAMA_PORT/props > $D/props.json; append n_ctx/total_slots/temperature/alias to $D/invariants.txt; require n_ctx=49152 total_slots=4 alias=\$(cat alias.txt) temperature=0 (else exit 21)"
  exit 0
fi
PID=$(cat $D/server.pid); BASE=$(cat $D/svm_base.txt); LE=$(cat $D/launch_epoch.txt); ALIAS=$(cat $D/alias.txt)
END=$(( $(date +%s) + MAXW )); LSZ=-1; LCH=$(date +%s)
while [ $(date +%s) -lt $END ]; do
  el=$(awk -v n=$(date +%s.%N) -v l=$LE 'BEGIN{printf "%.1f", n-l}')
  kill -0 $PID 2>/dev/null || { echo "$(date -u +%T) el=${el}s server died"; echo "$(date -u +%T) el=${el}s EXIT14 server died" >> $D/health_poll.log; tail -15 $D/server.log | cut -c1-250; exit 14; }
  h=$(curl -s -o /dev/null -m 3 -w %{http_code} localhost:$LLAMA_PORT/health)
  ma=$(awk '/^MemAvailable/{print $2}' /proc/meminfo)
  dmo=$(sudo -n dmesg 2>/dev/null); dmrc=$?
  if [ $dmrc = 0 ]; then err=$(printf '%s\n' "$dmo" | awk -F'[][]' -v L=$BASE '{x=$2; gsub(/ /,"",x)} x+0>=L && tolower($0) ~ /amdgpu.*(ring|reset|lost)/' | head -3)
  else err=""; [ -e $D/dmesg_unavailable.txt ] || echo "sudo -n dmesg failed (rc=$dmrc) during wait" > $D/dmesg_unavailable.txt; fi
  mg=$(curl -s --max-time 5 localhost:9310/temps | python3 -I -c "
import json,sys
try: d=json.load(sys.stdin)
except Exception: sys.exit(3)
if d.get('ok') is not True or d.get('missing_gpus') or not d.get('gpus'): sys.exit(4)
print(min(l['crit']-g['temps_c'][k] for g in d['gpus'] for k,l in g['limits_c'].items() if k in g['temps_c']))" 2>/dev/null)
  echo "$(date -u +%T) el=${el}s health=$h memavail_kb=$ma thermal_margin=${mg:-INVALID}" >> $D/health_poll.log
  if [ "$h" = 200 ]; then
    echo "$(ts) healthy after ${el} s" | tee $D/healthy.time
    curl -s -m 10 localhost:$LLAMA_PORT/props > $D/props.json
    python3 -I - "$D/props.json" "$ALIAS" >> $D/invariants.txt <<'PY'
import json, sys
p, alias = sys.argv[1], sys.argv[2]
try: d = json.load(open(p))
except Exception as e:
    print("props_read_error=%r INVARIANT_MISMATCH" % (e,)); sys.exit(0)
g = d.get("default_generation_settings") or {}
pr = g.get("params") or {}
n_ctx, slots, a = g.get("n_ctx", d.get("n_ctx")), d.get("total_slots"), d.get("model_alias")
temp = pr.get("temperature", g.get("temperature"))
print("props: n_ctx_per_slot=%s total_slots=%s model_alias=%s temperature=%s top_k=%s top_p=%s build_info=%s model_path=%s" % (
    n_ctx, slots, a, temp, pr.get("top_k", g.get("top_k")), pr.get("top_p", g.get("top_p")), d.get("build_info"), d.get("model_path")))
bad = []
if n_ctx != 49152: bad.append("n_ctx=%s!=49152" % n_ctx)
if slots != 4: bad.append("total_slots=%s!=4" % slots)
if a != alias: bad.append("alias=%s!=%s" % (a, alias))
if temp != 0: bad.append("temperature=%s!=0" % temp)
print("props_check=" + ("INVARIANT_MISMATCH " + ",".join(bad) if bad else "OK"))
PY
    tail -1 $D/invariants.txt | grep -q 'props_check=OK' || { echo "PROPS INVARIANT MISMATCH: see $D/invariants.txt"; exit 21; }
    exit 0
  fi
  [ -n "$err" ] && { echo "AMDGPU ERR since launch at ${el}s: $err" | tee -a $D/health_poll.log; exit 18; }
  [ "${ma:-0}" -lt 4194304 ] && { echo "MemAvailable ${ma} kB < 4 GB at ${el}s" | tee -a $D/health_poll.log; exit 19; }
  { [ -n "$mg" ] && [ "${mg%.*}" -ge 15 ]; } || { echo "thermal margin '${mg:-INVALID}' < 15 at ${el}s" | tee -a $D/health_poll.log; exit 20; }
  if awk -v e=$el 'BEGIN{exit !(e>=1200)}'; then echo "$(date -u +%T) el=${el}s did not become healthy in 20 min (health=$h)" | tee -a $D/health_poll.log; exit 17; fi
  sz=$(stat -c %s $D/server.log 2>/dev/null || echo 0); if [ "$sz" != "$LSZ" ]; then LSZ=$sz; LCH=$(date +%s); fi
  [ $(( $(date +%s) - LCH )) -ge $LOAD_STALL_S ] && { echo "$(date -u +%T) el=${el}s no server.log growth for ${LOAD_STALL_S}s while loading" | tee -a $D/health_poll.log; exit 17; }
  if awk -v e=$el 'BEGIN{exit !(e>=1140)}'; then sleep 3; else sleep 10; fi
done
echo "still loading: el=${el}s health=$h"; exit 11
