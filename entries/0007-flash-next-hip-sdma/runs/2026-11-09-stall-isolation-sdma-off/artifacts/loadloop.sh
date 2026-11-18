# Copy of the load loop used for the experiments (paths scrubbed to variables where they appear).
#!/bin/bash
# usage: loadloop.sh EXP  -- sequential cold x4 bench runs (seeds 0..) until the file STOP_LOAD exists
RES=$RESULTS_DIR/xxs-stall-20261109; EXP=$1; X=$RES/$EXP/load; mkdir -p $X
for s in 0 1 2 3 4 5 6 7 8; do [ -f $X/STOP_LOAD ] && break
  echo "$(date +%s) $(date -u +%T) seed $s start" >> $X/loadloop.log
  timeout 580 python3 $BENCH_CONC --url http://localhost:8400 --tokenize-url http://localhost:8400/tokenize --model local-flash-next-iq3 --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold --seed $s --out $X/bench_cold.jsonl > $X/bench_seed$s.out 2>&1
  echo "$(date +%s) $(date -u +%T) seed $s rc=$?" >> $X/loadloop.log
done
