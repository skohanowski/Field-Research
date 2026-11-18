#!/bin/bash
# run_vllm_27b_tp2.sh [--dry-run]   label vllm-27b-tp2: Qwen3.8-27B GPTQ-4bit, vLLM 0.31.0+rdna container (blivioniag/vllm-rdna:v0.31.0-extras), TP2, MTP 2, KVD=auto, port 8300, alias local-qwen-3.8-27b.
# Launch = run_vllm.sh (copy of vllm2/run-tp2-v031-fixed.sh). Cells: warm-up, single12k_cold, single12k_warm, single12k_exact_repeat, x4_cold, x4_warm (no interference cell: exists in FR 0005).
# One attempt only: no retries, no fallback. Cap = 2 x 45 min. Boot poll up to 25 min (init took 592 s with MTP in entry 0005). Status file written LAST by the exit trap; the container is always stopped there.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; for a in "$@"; do case $a in --dry-run) DRY=1;; *) echo "usage: run_vllm_27b_tp2.sh [--dry-run]"; exit 2;; esac; done
LABEL=vllm-27b-tp2; RUN=$ON/$LABEL; EST=$(est_min $LABEL); CAP=$(cap_s $LABEL)
CELLS="single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm"
if [ $DRY = 1 ]; then
  P=0; chk(){ [ -e "$1" ] && echo "[dry-run]   ok      $1" || { echo "[dry-run]   MISSING $1"; P=$((P+1)); }; }
  echo "[dry-run] ===== run $LABEL: vLLM TP2 MTP=2 KVD=auto est=${EST} min cap=$((CAP/60)) min (2x) folder=$RUN"
  echo "[dry-run] files referenced:"; for f in "$BENCH" "$GUARD" "$VRAM_SH" "$SNAP_SH" "$VLLM_MODEL_DIR" "$ON/common.sh" "$ON/env_capture.sh" "$ON/run_vllm.sh" "$ON/poll_vllm.sh" "$ON/cell_vllm.sh" "$ON/cells.sh" "$ON/watch.sh" "$ON/stop_vllm.sh" "$ON/sampler.sh"; do chk "$f"; done
  [ -e "$RUN" ] && echo "[dry-run]   NOTE run folder already exists (a real run would abort 12): $RUN"
  echo "[dry-run] time rule: now=$(date -u +%FT%TZ); a start at now would end by cap at $(date -u -d @$(( $(date +%s) + CAP )) +%FT%TZ); deadline $(date -u -d @$DEADLINE_EPOCH +%FT%TZ)"
  echo "[dry-run] cells in order: warmup $CELLS ; hang=${HANG_S}s watchdog every 30 s (vLLM: docker-log tail hash with access-log lines excluded + /metrics counters); cap kill at start+$((CAP/60)) min"
  echo "[dry-run] --- env_capture"; "$ON/env_capture.sh" "$RUN" vllm --dry-run
  echo "[dry-run] --- start"; MTP=2 KVD=auto "$ON/run_vllm.sh" "$RUN" --dry-run || P=$((P+1))
  echo "[dry-run] --- poll"; "$ON/poll_vllm.sh" "$RUN" 1500 --dry-run
  echo "[dry-run] --- cells"; for c in warmup $CELLS; do "$ON/cell_vllm.sh" "$RUN" "$c" --dry-run || P=$((P+1)); done
  echo "[dry-run] --- stop"; "$ON/stop_vllm.sh" "$RUN" --dry-run
  echo "[dry-run] ===== $LABEL: $P problem(s)"; [ $P = 0 ] && exit 0 || exit 1
fi
mkdir -p "$ON"
mkdir "$RUN" 2>/dev/null || { echo "ABORT: run folder $RUN already exists (fresh folder required)"; exit 12; }
START=$(date +%s); CAP_EPOCH=$((START+CAP))
OUTCOME=failed; REASON="run script ended before finishing"; WPID=""
note(){ echo "$*" >> "$RUN/run_notes.md"; }
on_exit(){ local rc=$? j
  trap - EXIT TERM INT
  if [ -n "$WPID" ]; then
    if [ -e "$RUN/ABORT" ]; then for j in $(seq 1 150); do kill -0 $WPID 2>/dev/null || break; sleep 1; done; fi
    kill $WPID 2>/dev/null; wait $WPID 2>/dev/null
  fi
  if [ -f "$RUN/container.id" ]; then
    "$ON/stop_vllm.sh" "$RUN" > "$RUN/stop.out" 2>&1; local s=$?
    log_ev "$RUN" "stop_vllm.sh rc=$s"
    if [ "$s" != 0 ]; then OUTCOME=failed; REASON="$REASON; STOP FAILED rc=$s ($(tail -2 "$RUN/stop.out" | oneline)) -- night aborted"; night_abort "stop of $LABEL failed rc=$s: check container/GPUs before anything else"; fi
  fi
  if [ -e "$RUN/ABORT" ] && [ "$OUTCOME" != skipped ]; then OUTCOME=failed; REASON="watchdog $(sed -n 's/^kind: //p' "$RUN/ABORT" | head -1): $(sed -n 's/^detail: //p' "$RUN/ABORT" | head -1); $REASON"; fi
  note ""; note "## Outcome ($(ts))"; note "status: $OUTCOME"; note "reason: $REASON"; [ -f "$RUN/cells_summary.txt" ] && { note "cells:"; sed 's/^/  /' "$RUN/cells_summary.txt" >> "$RUN/run_notes.md"; }
  log_ev "$RUN" "run end outcome=$OUTCOME (script rc=$rc)"
  [ "$OUTCOME" = failed ] && [ $rc != 0 ] && REASON="$REASON (script rc=$rc)"
  write_status "$RUN" "$OUTCOME" "$REASON"
  [ "$OUTCOME" = ok ] && exit 0 || exit 1; }
trap on_exit EXIT; trap 'exit 143' TERM; trap 'exit 130' INT
body(){
  { echo "# Run $LABEL"; echo; echo "- started: $(ts)  cap: $((CAP/60)) min (2 x $EST min estimate)  deadline: $(date -u -d @$DEADLINE_EPOCH +%FT%TZ)"
    echo "- config: vLLM container $VLLM_CONT, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR (GPTQ 4-bit), TP2, MTP=2, KVD=auto, port $VLLM_PORT, alias $VLLM_ALIAS"
    echo "- planned cells: warmup $CELLS (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)"
    echo "- GPU performance level is left as found; the value is in env_capture.txt"
    echo "- unknowns resolved at run time: container starts at all (docker_run.err, docker_boot.log), boot time (healthy.time), per-card VRAM (device_resolution.txt)"; echo; } > "$RUN/run_notes.md"
  log_ev "$RUN" "run start label=$LABEL cap_epoch=$CAP_EPOCH"
  if [ $((START+CAP+STOP_MARGIN_S)) -gt $DEADLINE_EPOCH ]; then OUTCOME=skipped; REASON="start + 2x estimate ($((CAP/60)) min) + ${STOP_MARGIN_S}s stop margin would pass 12:00 UTC"; return; fi
  [ -n "${GUARD_SINCE_UPTIME:-}" ] || export GUARD_SINCE_UPTIME=$(cut -d' ' -f1 /proc/uptime)
  "$ON/env_capture.sh" "$RUN" vllm >/dev/null 2>&1 || note "env_capture.sh returned non-zero"
  MTP=2 KVD=auto "$ON/run_vllm.sh" "$RUN" > "$RUN/start.out" 2>&1; local src=$?
  log_ev "$RUN" "run_vllm.sh rc=$src"
  if [ $src != 0 ]; then REASON="run_vllm.sh exit $src: $(tail -3 "$RUN/start.out" | oneline)"; return; fi
  export GUARD_SINCE_UPTIME=$(cat "$RUN/svm_base.txt")
  "$ON/watch.sh" "$RUN" vllm "$CAP_EPOCH" >> "$RUN/watch.out" 2>&1 & WPID=$!
  "$ON/poll_vllm.sh" "$RUN" 1500 > "$RUN/poll.out" 2>&1; local prc=$?
  log_ev "$RUN" "poll_vllm.sh rc=$prc"
  case $prc in
    0) ;;
    1) REASON="container died or run aborted during boot (poll exit 1): $(grep -a -iE 'error|exception|not supported|invalid|unrecognized' "$RUN/docker_boot.log" 2>/dev/null | tail -3 | oneline)"; return;;
    2) REASON="host RAM < 2 GB during boot (poll exit 2); container stopped"; return;;
    3) REASON="not ready after 25 min (poll exit 3)"; return;;
    *) REASON="poll_vllm.sh exit $prc"; return;;
  esac
  {
    echo "label=$LABEL"; echo "vram_before_mb=$(sed -n 's/^vram_mb_sysfs=//p' "$RUN/vram_before.txt") vram_after_load_mb=$(gpu_vram_mb)"
    echo "healthy: $(cat "$RUN/healthy.time")"; echo "--- docker inspect args:"; docker inspect --format '{{range .Args}}{{.}} {{end}}' $VLLM_CONT 2>&1 | head -c 1500; echo
    echo "--- boot log lines (speculative/attention/backend/kv/quant):"; grep -a -iE 'speculative|attention backend|kv cache|quant|mtp' "$RUN/docker_boot.log" | head -25 | cut -c1-240
  } > "$RUN/device_resolution.txt" 2>&1
  note "- healthy: $(cat "$RUN/healthy.time")"
  # build identity inside the running container (read-only; background, bounded by timeout, any failure records "unavailable"; never fails or delays the run). Does not import vllm (no GPU/CPU load): package metadata + _version.py text only.
  ( IBP='import importlib.metadata as m, importlib.util as u, os
try: print("pip_vllm_version=" + m.version("vllm"))
except Exception: print("pip_vllm_version=unavailable")
try: print("direct_url.json=" + str(m.distribution("vllm").read_text("direct_url.json")).strip()[:500])
except Exception: print("direct_url.json=unavailable")
try:
    sp = u.find_spec("vllm"); d = os.path.dirname(sp.origin); print("vllm_dir=" + d)
    print("_version.py=" + open(os.path.join(d, "_version.py")).read()[-700:].replace(chr(10), " | "))
except Exception: print("_version.py=unavailable")'
    { echo "captured_utc=$(ts) container=$VLLM_CONT"; { timeout 20 docker exec $VLLM_CONT python3 -c "$IBP" 2>&1 || timeout 20 sudo -n docker exec $VLLM_CONT python3 -c "$IBP" 2>&1; } | head -c 3000; } > "$RUN/.image_build.tmp" 2>&1
    grep -q 'pip_vllm_version=' "$RUN/.image_build.tmp" || echo "container_build_identity=unavailable" >> "$RUN/.image_build.tmp"
    mv -f "$RUN/.image_build.tmp" "$RUN/image_build_identity.txt" ) >/dev/null 2>&1 &
  local done_list="" short="" fatal="" c crc
  "$ON/cell_vllm.sh" "$RUN" warmup > "$RUN/cells_warmup.out" 2>&1; crc=$?
  if [ $crc != 0 ]; then REASON="warm-up request failed (cells.sh exit $crc)"; return; fi
  for c in $CELLS; do
    kill -0 $WPID 2>/dev/null || { REASON="watchdog died before cell $c (fail closed)"; return; }
    [ -e "$RUN/ABORT" ] && break
    [ $(date +%s) -ge $CAP_EPOCH ] && { OUTCOME=failed; REASON="hard cap (2x estimate) reached before cell $c; cells complete:${done_list:- none}"; return; }
    log_ev "$RUN" "cell $c start"
    "$ON/cell_vllm.sh" "$RUN" "$c" > "$RUN/cells_$c.out" 2>&1; crc=$?
    log_ev "$RUN" "cell $c rc=$crc"
    case $crc in 0) done_list="$done_list $c";; 26) short="$short $c";; *) fatal="$c rc=$crc"; break;; esac
  done
  if [ -n "$fatal" ]; then REASON="cell $fatal ($(tail -2 "$RUN/cells_${fatal%% *}.out" | oneline)); cells complete:${done_list:- none}"; return; fi
  if [ -e "$RUN/ABORT" ]; then REASON="aborted by watchdog; cells complete:${done_list:- none}"; return; fi
  if [ $(date +%s) -ge $CAP_EPOCH ]; then OUTCOME=failed; REASON="hard cap (2x estimate) reached after the last cell; cells complete:${done_list:- none}"; return; fi
  local planned=0 got=0; for c in $CELLS; do planned=$((planned+1)); done; for c in $done_list; do got=$((got+1)); done
  if [ -n "$short" ]; then OUTCOME=partial; REASON="cells with missing/invalid rows:$short; cells complete:${done_list:- none}"; return; fi
  if [ $got != $planned ]; then OUTCOME=partial; REASON="only $got of $planned cells complete:${done_list:- none}"; return; fi
  OUTCOME=ok; REASON="all $planned cells complete with valid rows:$done_list"
}
body
