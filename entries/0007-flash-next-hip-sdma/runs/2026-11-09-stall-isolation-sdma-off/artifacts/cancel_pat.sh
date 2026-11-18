#!/bin/bash
# usage: cancel_pat.sh EXP -- every 45 s, up to 12 times (until STOP_LOAD): a streaming chat request with ~9k-token unique prompt, cut client-side by curl --max-time 12
RES=${RES:?results directory}; EXP=$1; X=$RES/$EXP/load; mkdir -p $X
for i in $(seq 1 12); do [ -f $X/STOP_LOAD ] && break
  python3 -I - $i > $X/cancel_req_$i.json <<'PY'
import json, random, sys
random.seed(1000 + int(sys.argv[1]))
w = ["alpha","bravo","delta","echo","gamma","kilo","lima","omega","sigma","theta","zeta","north","river","stone","amber"]
txt = " ".join(random.choice(w) + str(random.randint(0, 9999)) for _ in range(7000))
print(json.dumps({"model": "local-flash-next-iq3", "stream": True, "max_tokens": 300, "temperature": 0, "messages": [{"role": "user", "content": txt + "\nSummarise the above in one line."}]}))
PY
  curl -s -N --max-time 12 http://localhost:8400/v1/chat/completions -H 'Content-Type: application/json' -d @$X/cancel_req_$i.json > /dev/null 2>&1
  echo "$(date +%s) $(date -u +%T) cancel_req $i curl_rc=$?" >> $X/cancel_pat.log
  for k in $(seq 1 9); do [ -f $X/STOP_LOAD ] && break; sleep 5; done
done
