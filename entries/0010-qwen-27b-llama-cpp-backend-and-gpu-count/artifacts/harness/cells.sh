#!/bin/bash
# cells.sh RUNDIR ENGINE CELL [--dry-run]    ENGINE = llama | vllm
# CELL = warmup | single12k_cold | single12k_warm | single12k_exact_repeat | x4_cold | x4_warm | interference_2x40k
# Combines arms/x4.sh and matrix-20261109/bench_vulkan_single.sh (and vllm2/cell.sh for the vLLM flags). ONE foreground bench_conc.py call per seed, each wrapped in timeout 580,
# guard + publisher snapshot before every seed, 20 s snapshots during it. bench_conc.py is called read-only from $WORK/bench.
# Cell definitions (plan section 2):  cold seeds 0,1,2; warm seeds 0 (PRIMER, excluded from tables by seed number) 1 2 3; exact_repeat = warm seed 3 once more on the same instance;
#   single = --conc 1 --max-tokens 600; x4 = --conc 4 --max-tokens 400; interference = --prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token seeds 0,1.
# Rows go to $RUN/cells/<CELL>/bench.jsonl. Exit: 0 cell complete; 26 bench rc 0 but rows missing/invalid (non-fatal, run continues, run ends 'partial');
# 20 server not running; 21 publisher not ok; 22 guard failed; 23 server died; 24 warm seed order; 25 duplicate seed; 27 warm-up failed; 28 ABORT file present (watchdog tripped); other = bench rc (124 = timeout 580).
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
RD=${POS[0]:?usage: cells.sh RUNDIR ENGINE CELL [--dry-run]}; ENGINE=${POS[1]:?}; CELL=${POS[2]:?}
D=$RD; O=$D/cells/$CELL
case $ENGINE in
  llama) URL=http://localhost:$LLAMA_PORT; ALIAS=${ALIAS:-$(cat "$D/alias.txt" 2>/dev/null || echo ALIAS_FROM_alias.txt)}
         EP=(--url "$URL" --tokenize-url "$URL/tokenize" --model "$ALIAS");;
  vllm)  URL=http://localhost:$VLLM_PORT; ALIAS=$VLLM_ALIAS
         EP=(--url "$URL" --vllm --model "$VLLM_ALIAS" --tokens-per-char 0.27);;      # vllm2/cell.sh:10 (no /tokenize endpoint)
  *) echo "bad ENGINE"; exit 2;;
esac
S12=(--prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --no-think)
X4=(--prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think)
case $CELL in
  warmup) ;;
  single12k_cold)         CA=("${S12[@]}" --cold); SEEDS="0 1 2"; NR=1;;
  single12k_warm)         CA=("${S12[@]}" --warm); SEEDS="0 1 2 3"; NR=1;;
  single12k_exact_repeat) CA=("${S12[@]}" --warm); SEEDS="3"; NR=1;;
  x4_cold)                CA=("${X4[@]}" --cold); SEEDS="0 1 2"; NR=4;;
  x4_warm)                CA=("${X4[@]}" --warm); SEEDS="0 1 2 3"; NR=4;;
  interference_2x40k)     CA=(--prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token); SEEDS="0 1"; NR=2;;
  *) echo "bad CELL $CELL"; exit 2;;
esac
WARMJSON='{"messages":[{"role":"user","content":"Name one fact about the moon."}],"max_tokens":16,"temperature":0,"stream":false}'
[ "$ENGINE" = vllm ] && WARMJSON='{"model":"'$VLLM_ALIAS'","messages":[{"role":"user","content":"Name one fact about the moon."}],"max_tokens":16,"temperature":0,"stream":false}'
if [ $DRY = 1 ]; then
  [ -f "$BENCH" ] || { echo "[dry-run] MISSING $BENCH"; exit 2; }
  if [ "$CELL" = warmup ]; then echo "[dry-run] $CELL: curl -s -m 300 $URL/v1/chat/completions -d '$WARMJSON' > $D/warmup.json (once; rc != 0 or no choices => exit 27)"; exit 0; fi
  echo "[dry-run] $CELL ($ENGINE): rows -> $O/bench.jsonl ; expects $NR valid rows (status ok, numeric ttft_s) per seed"
  for s in $SEEDS; do P=""; [ "$CELL" = single12k_warm ] || [ "$CELL" = x4_warm ] && [ $s = 0 ] && P=" (PRIMER)"
    echo "[dry-run]   seed $s$P: snap.sh pre; guard.sh; tele before; (snap.sh every 20 s); timeout 580 python3 $BENCH ${EP[*]} ${CA[*]} --seed $s --out $O/bench.jsonl > $O/bench_seed$s.out 2>&1; tele after; snap.sh post"; done
  fs=${SEEDS%% *}; BV=(); [ "$ENGINE" = vllm ] && BV=(--vllm --tokens-per-char 0.27)
  echo "[dry-run]   bench_conc.py own --dry-run (parses these flags, verifies the prompt corpus sha, sends nothing): $(timeout 120 python3 "$BENCH" --dry-run "${BV[@]}" "${CA[@]}" --seed $fs 2>&1 | head -1 | cut -c1-200)"
  exit 0
fi
[ -d "$D" ] || { echo "no run folder"; exit 2; }
if [ "$ENGINE" = llama ]; then PID=$(cat $D/server.pid 2>/dev/null); fi
alive(){ if [ "$ENGINE" = llama ]; then kill -0 "$PID" 2>/dev/null; else dk_ps | awk '{print $1}' | grep -qx "$VLLM_CONT"; fi; }
tele(){ { echo "--- $1 $(date -u +%T)"; grep -E '^(MemAvailable|Cached)' /proc/meminfo | tr '\n' ' '; echo
  [ "$ENGINE" = llama ] && { grep -E 'VmRSS|RssFile|RssAnon' /proc/$PID/status | tr '\n' ' '; echo; }
  echo "vram_mb_sysfs: $(gpu_vram_mb) power_w: $(gpu_power_w)"; } >> $O/run_telemetry.log; }
if [ "$CELL" = warmup ]; then
  [ -f $D/warmup.done ] && { echo "warm-up already done"; exit 0; }
  alive || { echo "server not running"; exit 20; }
  curl -s -m 300 $URL/v1/chat/completions -H 'Content-Type: application/json' -d "$WARMJSON" > $D/warmup.json; wrc=$?
  touch $D/warmup.done
  python3 -I -c "import json,sys;d=json.load(open(sys.argv[1]));m=d['choices'][0]['message'];print('warmup content=%r'%(m.get('content'),))" $D/warmup.json || { echo "warm-up failed (curl rc=$wrc)"; exit 27; }
  exit 0
fi
mkdir -p "$O"
seed_present(){ [ -f "$O/bench.jsonl" ] && python3 -I -c "
import json,sys
sys.exit(0 if any(json.loads(l).get('seed')==int(sys.argv[2]) for l in open(sys.argv[1]) if l.strip()) else 1)" "$O/bench.jsonl" $1; }
rows_ok(){ python3 -I -c "
import json,sys
rows=[json.loads(l) for l in open(sys.argv[1]) if l.strip()] if __import__('os').path.exists(sys.argv[1]) else []
sel=[r for r in rows if r.get('seed')==int(sys.argv[2])]
ok=[r for r in sel if r.get('status')=='ok' and isinstance(r.get('ttft_s'),(int,float))]
print('rows=%d ok=%d need=%d'%(len(sel),len(ok),int(sys.argv[3]))); sys.exit(0 if len(ok)==int(sys.argv[3]) else 1)" "$O/bench.jsonl" $1 $NR; }
FAIL=0; SHORT=0; DONE=""
for s in $SEEDS; do
  [ -e "$D/ABORT" ] && { echo "ABORT file present: $(head -c 300 $D/ABORT | tr '\n' ' ')"; FAIL=28; break; }
  seed_present $s && { echo "ABORT: seed $s already in $O/bench.jsonl"; FAIL=25; break; }
  case $CELL in single12k_warm|x4_warm) [ $s != 0 ] && ! seed_present 0 && { echo "ABORT: warm seed $s requested but PRIMER seed 0 not on file"; FAIL=24; break; };; esac
  if [ "$CELL" = single12k_exact_repeat ]; then
    python3 -I -c "
import json,sys
sys.exit(0 if any(json.loads(l).get('seed')==3 and json.loads(l).get('status')=='ok' for l in open(sys.argv[1]) if l.strip()) else 1)" "$D/cells/single12k_warm/bench.jsonl" 2>/dev/null \
      || { echo "ABORT: exact_repeat needs warm seed 3 on file in single12k_warm"; FAIL=24; break; }
  fi
  alive || { echo "server not running"; FAIL=20; break; }
  TAG=""; { [ "$CELL" = single12k_warm ] || [ "$CELL" = x4_warm ]; } && [ $s = 0 ] && TAG=" PRIMER"
  "$SNAP_SH" $O/thermal.log "$CELL seed$s$TAG pre" || { echo "PUBLISHER NOT OK before seed $s"; FAIL=21; break; }
  g=$("$GUARD"); grc=$?; echo "$g" >> $O/guard_runs.txt; [ $grc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL before seed $s: $g"; FAIL=22; break; }
  echo "CMD: python3 $BENCH ${EP[*]} ${CA[*]} --seed $s --out $O/bench.jsonl${TAG:+  [$TAG]}" | tee -a $O/bench_cmds.txt
  tele "seed$s$TAG before"
  ( while sleep 20; do "$SNAP_SH" $O/thermal.log "$CELL seed$s during" >/dev/null 2>&1; done ) & SNP=$!
  echo "$CELL seed $s $(date +%s)" > $D/cell.active
  timeout 580 python3 $BENCH "${EP[@]}" "${CA[@]}" --seed $s --out $O/bench.jsonl > $O/bench_seed$s.out 2>&1 &
  BP=$!; echo $BP > $D/bench.pid; wait $BP; rc=$?; rm -f $D/bench.pid $D/cell.active
  kill $SNP 2>/dev/null; wait $SNP 2>/dev/null
  tele "seed$s$TAG after"
  echo "seed$s$TAG rc=$rc" | tee -a $O/bench_rc.txt
  "$SNAP_SH" $O/thermal.log "$CELL seed$s post" || echo "PUBLISHER NOT OK after seed $s"
  tail -6 $O/bench_seed$s.out
  alive || { echo "SERVER DIED during seed $s"; FAIL=23; break; }
  [ -e "$D/ABORT" ] && { echo "ABORT file present after seed $s"; FAIL=28; break; }
  [ $rc = 0 ] || { FAIL=$rc; break; }
  r=$(rows_ok $s) && echo "seed $s $r" | tee -a $O/rows_check.txt || { echo "seed $s ROWS INVALID: $r" | tee -a $O/rows_check.txt; SHORT=1; }
  DONE="$DONE $s"
done
if [ $FAIL = 0 ] && [ $SHORT = 1 ]; then FAIL=26; fi
echo "$CELL ENGINE=$ENGINE rc=$FAIL seeds_done=[${DONE# }] of [$SEEDS]" >> $D/cells_summary.txt
exit $FAIL
