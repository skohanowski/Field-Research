#!/usr/bin/env bash
# Run the single-stream or four-stream 12k-prompt cells against a running server, one benchmark call per seed.
#
#   ARM_KIND=llama|strata  CELL=single|x4  PHASE=cold|warm  [SEEDS="0 1 2"]  run_cells.sh
#
# Cells as run:
#   single: --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think
#   x4:     --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think
#   cold:   seeds 0 1 2 (each seed a different prompt)
#   warm:   seeds 0 1 2 3; seed 0 primes the prompt cache and is excluded from medians.
# llama.cpp servers were sized with the server /tokenize endpoint (prompt_n 12064-12074). The Strata runs used
# --tokens-per-char 0.2565 instead (prompt_n 12001-12012); the reason is not recorded.
#
# The benchmark client bench_conc.py (flags: --url --tokenize-url --tokens-per-char --model --prompt-tokens --conc
# --runs --max-tokens --cold|--warm --no-think --seed --out) is not included in this repository.
#
# Environment variables (defaults in brackets):
#   BENCH_CONC    path to bench_conc.py                           [./bench_conc.py]
#   BASE_URL      server base URL                                 [http://localhost:8400]
#   MODEL_ALIAS   model name sent with requests (x4 and Strata)   [local-flash-next-iq3]
#   OUT_DIR       output directory                                [./cells-$ARM_KIND-$CELL]
#   THERMAL_GUARD guard script run before every seed; empty skips [directory of this script]/thermal_guard.sh
#   CALL_TIMEOUT_S  per-call timeout                              [580]
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARM_KIND="${ARM_KIND:?llama|strata}"; CELL="${CELL:?single|x4}"; PHASE="${PHASE:?cold|warm}"
BENCH_CONC="${BENCH_CONC:-./bench_conc.py}"; BASE_URL="${BASE_URL:-http://localhost:8400}"
MODEL_ALIAS="${MODEL_ALIAS:-local-flash-next-iq3}"; OUT_DIR="${OUT_DIR:-./cells-$ARM_KIND-$CELL}"
THERMAL_GUARD="${THERMAL_GUARD-$HERE/thermal_guard.sh}"; CALL_TIMEOUT_S="${CALL_TIMEOUT_S:-580}"
case "$CELL" in single) SHAPE="--conc 1 --runs 1 --max-tokens 600";; x4) SHAPE="--conc 4 --runs 1 --max-tokens 400";; *) echo "bad CELL" >&2; exit 2;; esac
case "$ARM_KIND" in llama) TOK="--tokenize-url $BASE_URL/tokenize";; strata) TOK="--tokens-per-char 0.2565";; *) echo "bad ARM_KIND" >&2; exit 2;; esac
case "$PHASE" in cold) DEFAULT_SEEDS="0 1 2"; MODE=--cold;; warm) DEFAULT_SEEDS="0 1 2 3"; MODE=--warm;; *) echo "bad PHASE" >&2; exit 2;; esac
SEEDS="${SEEDS:-$DEFAULT_SEEDS}"
mkdir -p "$OUT_DIR"
if [ ! -f "$OUT_DIR/warmup.done" ]; then   # one short request to load the model path before the first seed
  curl -s -m 300 "$BASE_URL/v1/chat/completions" -H 'Content-Type: application/json' \
    -d '{"messages":[{"role":"user","content":"Name one fact about the moon."}],"max_tokens":16,"temperature":0,"stream":false}' > "$OUT_DIR/warmup.json"
  touch "$OUT_DIR/warmup.done"
fi
for s in $SEEDS; do
  if [ -n "$THERMAL_GUARD" ]; then
    g="$("$THERMAL_GUARD")"; rc=$?; echo "$g" >> "$OUT_DIR/guard_runs.txt"
    [ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL before seed $s: $g" >&2; exit 22; }
  fi
  tag=""; [ "$PHASE" = warm ] && [ "$s" = 0 ] && tag=" [PRIMER]"
  cmd=(python3 "$BENCH_CONC" --url "$BASE_URL" $TOK --model "$MODEL_ALIAS" --prompt-tokens 12000 $SHAPE $MODE --no-think --seed "$s" --out "$OUT_DIR/bench_$PHASE.jsonl")
  echo "CMD: ${cmd[*]}$tag" | tee -a "$OUT_DIR/bench_cmds.txt"
  timeout "$CALL_TIMEOUT_S" "${cmd[@]}" > "$OUT_DIR/bench_${PHASE}_seed$s.out" 2>&1; rc=$?
  echo "$PHASE$s rc=$rc" | tee -a "$OUT_DIR/bench_rc.txt"
  [ $rc = 0 ] || exit $rc
done
