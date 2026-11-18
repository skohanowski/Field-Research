#!/bin/bash
# watch.sh RUNDIR ENGINE CAP_EPOCH   -- hang/safety watchdog for the lifetime of one server (run in the background by the run script). ENGINE = llama | vllm.
# Copy/adaptation of common/watchdog.sh (guard every 30 s) extended with: hard wall-clock cap, server-liveness, and a progress-based hang detector for BOTH engines.
# Every WATCH_INTERVAL (30) s it checks, in order:
#   1. now >= CAP_EPOCH (run start + 2 x estimate)                      -> kind=cap
#   2. server pid gone / container not listed (and no deliberate stop)  -> kind=server_died
#   3. guard_on.sh (publisher, margin >= 15 C, MemAvailable, amdgpu since run start) -> kind=guard
#   4. while $D/cell.active exists (a bench call is running): progress signature = server.log size (llama) or docker-log tail hash (vllm) + /metrics token counters;
#      unchanged for HANG_S (300) s, or health not 200 on 3 consecutive polls -> kind=hang
# On a trip: write $D/ABORT (kind + detail) FIRST, collect evidence into $D/evidence/ BEFORE killing, kill the running bench (bench.pid), stop the server
# (stop_llama.sh / stop_vllm.sh), and if that stop fails write $ON/ABORT_NIGHT. It exits when $D/stopping exists (deliberate stop) or after a trip.
source "$(dirname "$(readlink -f "$0")")/common.sh"
D=${1:?usage: watch.sh RUNDIR ENGINE CAP_EPOCH}; ENGINE=${2:?}; CAP_EPOCH=${3:?}
IV=${WATCH_INTERVAL:-30}
if [ "$ENGINE" = llama ]; then URL=http://localhost:$LLAMA_PORT; HURL=$URL/health; PID=$(cat "$D/server.pid" 2>/dev/null); else URL=http://localhost:$VLLM_PORT; HURL=$URL/v1/models; fi
alive(){ if [ "$ENGINE" = llama ]; then kill -0 "$PID" 2>/dev/null; else dk_ps | awk '{print $1}' | grep -qx "$VLLM_CONT"; fi; }
# vLLM progress log signature: the watchdog's own curls land in the uvicorn access log (new ephemeral port each time) and the stats logger prints a timestamped line every 10 s,
# so a raw tail hash always changes. Drop access-log lines; hash the last 5 remaining non-stats lines (periodic lines such as shm_broadcast 'No available shared memory broadcast block' carry a fresh timestamp every 60 s, so the '(proc pid=N) LEVEL MM-DD HH:MM:SS [file.py:N] ' prefix is stripped from them too), plus the last stats line with its timestamp prefix stripped (running/waiting/throughput/KV%).
vllm_sig_log(){ local t; t=$( { docker logs --tail 300 $VLLM_CONT 2>&1 || sudo -n docker logs --tail 300 $VLLM_CONT 2>&1; } | grep -Ev '"(GET|POST|HEAD) [^"]*" [0-9]{3}' )
  { printf '%s\n' "$t" | grep -v 'loggers.py' | sed -E 's/^.*\[[A-Za-z_0-9]+\.py:[0-9]+\] //' | tail -5; printf '%s\n' "$t" | grep 'loggers.py' | tail -1 | sed 's/^.*loggers\.py:[0-9]*\] //'; } | md5sum | cut -c1-12; }
sig(){ local s
  if [ "$ENGINE" = llama ]; then s="log=$(stat -c %s "$D/server.log" 2>/dev/null)"; else s="log=$(vllm_sig_log)"; fi
  echo "$s $(curl -s -m 5 $URL/metrics | grep -E '^(llamacpp:(tokens_predicted|prompt_tokens)_total|vllm:(generation_tokens|prompt_tokens)_total)' | tr '\n' ' ')"; }
evidence(){ local E=$D/evidence; mkdir -p "$E"
  tail -500 "$D/server.log" > "$E/server.log.tail500" 2>&1
  tail -50 "$D/sampler.log" > "$E/sampler.log.tail" 2>&1
  { sudo -n dmesg 2>&1 | tail -300; } > "$E/dmesg.tail300" 2>&1
  curl -s -m 5 $HURL > "$E/health.txt" 2>&1; curl -s -m 5 $URL/slots > "$E/slots.json" 2>&1; curl -s -m 5 $URL/metrics > "$E/metrics.txt" 2>&1
  [ "$ENGINE" = llama ] && ps -o pid,stat,pcpu,etime,rss,wchan:20 -p "$PID" > "$E/ps.txt" 2>&1
  { docker logs --tail 500 $VLLM_CONT 2>&1 || sudo -n docker logs --tail 500 $VLLM_CONT 2>&1; } > "$E/docker_logs.tail500" 2>/dev/null
  { echo "vram_mb_sysfs=$(gpu_vram_mb) power_w=$(gpu_power_w)"; timeout 60 "$VRAM_SH" 2>&1 | tail -1; } > "$E/vram.txt"
  "$SNAP_SH" "$E/thermal.txt" "evidence" >/dev/null 2>&1
  ls -t "$D"/cells/*/bench_seed*.out 2>/dev/null | head -1 | xargs -r tail -30 > "$E/last_bench_out.txt" 2>&1; }
trip(){ local kind=$1 detail; detail=$(oneline <<<"$2")
  [ -e "$D/ABORT" ] && exit 0
  { echo "kind: $kind"; echo "detail: $detail"; echo "when: $(ts)"; } > "$D/ABORT.tmp.$$" && mv -f "$D/ABORT.tmp.$$" "$D/ABORT"
  echo "$(ts) WATCHDOG TRIP kind=$kind detail=$detail" >> "$D/watch.log"
  evidence
  if [ -f "$D/bench.pid" ]; then bp=$(cat "$D/bench.pid"); kill -TERM "$bp" 2>/dev/null; sleep 3; kill -KILL "$bp" 2>/dev/null; fi
  if [ "$ENGINE" = llama ]; then "$ON/stop_llama.sh" "$D" > "$D/stop_watchdog.log" 2>&1; src=$?; else "$ON/stop_vllm.sh" "$D" > "$D/stop_watchdog.log" 2>&1; src=$?; fi
  echo "$(ts) watchdog stop rc=$src" >> "$D/watch.log"
  [ $src = 0 ] || night_abort "watchdog could not stop the server of $(basename "$D") cleanly (stop rc=$src, trip kind=$kind): do not start anything else"
  exit 0; }
BASEUP=$(cat "$D/svm_base.txt" 2>/dev/null || cut -d' ' -f1 /proc/uptime)
last_sig=""; last_act=""; last_change=$(date +%s); hfail=0
echo "$(ts) watchdog start engine=$ENGINE cap_epoch=$CAP_EPOCH interval=$IV hang_s=$HANG_S" >> "$D/watch.log"
while :; do
  sleep "$IV"
  [ -e "$D/stopping" ] && { echo "$(ts) deliberate stop seen; watchdog exits" >> "$D/watch.log"; exit 0; }
  now=$(date +%s)
  [ "$now" -ge "$CAP_EPOCH" ] && trip cap "hard wall-clock cap (2x estimate) reached"
  alive || { [ -e "$D/stopping" ] && exit 0; trip server_died "server process/container gone while the run was active"; }
  g=$(GUARD_SINCE_UPTIME=$BASEUP "$GUARD" 2>&1); grc=$?
  { [ $grc = 0 ] && [[ "$g" == guard* ]]; } || trip guard "guard failed rc=$grc: $g"
  if [ -f "$D/cell.active" ]; then
    act=$(cat "$D/cell.active" 2>/dev/null); s=$(sig)
    if [ "$act" != "$last_act" ]; then last_act=$act; last_sig=$s; last_change=$now; hfail=0
    elif [ "$s" != "$last_sig" ]; then last_sig=$s; last_change=$now; fi
    h=$(curl -s -o /dev/null -m 10 -w %{http_code} $HURL)
    if [ "$h" = 200 ]; then hfail=0; else hfail=$((hfail+1)); fi
    [ $hfail -ge 3 ] && trip hang "health/models endpoint not 200 on $hfail consecutive polls (last=$h) during $act"
    [ $((now-last_change)) -ge "$HANG_S" ] && trip hang "no progress for $((now-last_change)) s during '$act' (log size / token counters unchanged: $s)"
  else last_act=""; last_change=$now; hfail=0; fi
done
