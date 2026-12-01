#!/usr/bin/env bash
# run_batch.sh NAME 'KWARGS_JSON' prompt-id... ; runs the prompts concurrently (<=4), waits for all.
NAME=$1; KW=$2; shift 2
D=<think-matrix>
mkdir -p $D/diag/runs
for p in "$@"; do
  python3 $D/diag/stream_client.py $D/prompts/aider-$p.json $D/diag/runs/$NAME/$p --max-tokens 16000 --kwargs "$KW" > $D/diag/runs/$NAME.$p.out 2>&1 &
done
wait
