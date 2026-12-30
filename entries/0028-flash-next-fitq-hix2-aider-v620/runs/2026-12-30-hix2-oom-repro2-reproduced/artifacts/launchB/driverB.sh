#!/bin/bash
# Launch B driver: server (instrumented, SESSA args), Aider diag container, watchdog. Stops only what it started.
O=<work>/run/hix2-oom
R=$O/repro2; LOG=$R/hixB.log; D=$R/driverB.log
ts(){ date -u +%T; }
echo "$(ts) driver start" >> $D
nohup setsid $O/repro/serve-instr-hip.sh $LOG > /dev/null 2>&1 &
sleep 3; SP=$(pgrep -f 'instr-hip-out/bin/hix2 serve'); echo $SP > $R/serverB.pid; echo "$(ts) server pid $SP" >> $D
nohup $R/mon.sh $SP x > $R/monB.log 2>&1 &
for i in $(seq 1 90); do grep -q 'listening' $LOG 2>/dev/null && break; kill -0 $SP 2>/dev/null || { echo "$(ts) SERVER_DIED_BEFORE_LISTEN" >> $D; exit 1; }; sleep 5; done
echo "$(ts) listening" >> $D
nohup setsid $R/aider-cmd.sh > $O/repro/aider-diag/container_stdout.txt 2>&1 &
sleep 5; date +%s > $R/loadB_start; echo "$(ts) container started" >> $D
END=$(( $(date +%s) + 75*60 ))
stop_all(){ docker stop -t 10 hix2-oom-aider-diag >> $D 2>&1; docker rm -f hix2-oom-aider-diag >> $D 2>&1;
  kill -TERM $SP 2>/dev/null; for j in $(seq 1 12); do kill -0 $SP 2>/dev/null || break; sleep 5; done; kill -0 $SP 2>/dev/null && { echo "$(ts) KILL after 60s" >> $D; kill -KILL $SP; }; echo "$(ts) all stopped" >> $D; }
while true; do
  sleep 10
  if ! kill -0 $SP 2>/dev/null; then echo "$(ts) SERVER_GONE reason=server_died" >> $D; docker stop -t 5 hix2-oom-aider-diag >> $D 2>&1; docker rm -f hix2-oom-aider-diag >> $D 2>&1; echo "$(ts) container stopped" >> $D; break; fi
  if ! docker ps -q --filter name=hix2-oom-aider-diag | grep -q .; then echo "$(ts) CONTAINER_ENDED (benchmark end)" >> $D; stop_all; break; fi
  [ $(date +%s) -ge $END ] && { echo "$(ts) TIME_LIMIT 75min" >> $D; stop_all; break; }
  L=$(tail -1 $R/monB.log); 
  for j in $(echo "$L" | grep -o 'j=[0-9]*' | cut -d= -f2); do [ "$j" -ge 90 ] && { echo "$(ts) HOT $L" >> $D; stop_all; exit 3; }; done
  A=$(echo "$L" | grep -o 'avail_gb=[0-9.]*' | cut -d= -f2); [ -n "$A" ] && awk -v a=$A 'BEGIN{exit !(a<6)}' && { echo "$(ts) LOWMEM $L" >> $D; stop_all; exit 4; }
  echo "$L" | grep -q amdgpu_k && ! echo "$L" | grep -q "amdgpu_k=0" && { echo "$(ts) AMDGPU $L" >> $D; stop_all; exit 5; }
done
echo "$(ts) driver end" >> $D
