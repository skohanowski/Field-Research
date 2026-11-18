#!/bin/bash
# run_llama.sh --label L --backend hip|vulkan --gpus 1|2 --mtp on|off --sdma default|0 --alias A --cells "c1 c2 ..." [--model 27b|fn] [--fallback-ok] [--dry-run]
# Engine behind the four llama.cpp run scripts (run_v27_1gpu.sh run_v27_2gpu.sh run_h27_1gpu.sh run_h27_2gpu.sh). Folder: $ON/<label>/ . Status file written LAST.
# Adapted for the fn-mtp-sidecar-20261118 harness: MTP runs pass the sidecar head with -md; the run notes and the MTP verdict are derived from server.log and the result rows (drafted AND accepted tokens above zero), not from the request.
# Status meaning: ok = server healthy, every planned cell complete with valid rows, server stopped and GPUs idle (MTP runs: also draft context created in the log and drafted and accepted tokens above zero: see classify_run.sh). partial = ran to the end but >= 1 cell has missing/invalid rows, or an MTP run with zero drafts. Memory (VRAM/GTT per card) is only recorded in run_notes.md with a "memory record: complete|incomplete (reason)" line; it never changes the status.
# failed = anything else that started (start failure, not healthy, hang, cap, guard trip, cell failure, MTP requested but not active, stop failure) -- cells that did finish keep their rows.
# skipped = never started (2x estimate would pass the deadline). A run folder without status.txt counts as failed.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; LABEL=""; BACKEND=""; GPUS=""; MTP=""; SDMA=""; ALIAS=""; CELLS=""; FBOK=0; MKEY=27b
while [ $# -gt 0 ]; do case $1 in
  --dry-run) DRY=1;; --label) LABEL=$2; shift;; --backend) BACKEND=$2; shift;; --gpus) GPUS=$2; shift;; --mtp) MTP=$2; shift;; --sdma) SDMA=$2; shift;;
  --alias) ALIAS=$2; shift;; --cells) CELLS=$2; shift;; --fallback-ok) FBOK=1;; --model) MKEY=$2; shift;; *) echo "unknown option $1"; exit 2;; esac; shift; done
[ -n "$LABEL" ] && [ -n "$ALIAS" ] && [ -n "$CELLS" ] && [[ "$BACKEND" =~ ^(hip|vulkan)$ ]] && [[ "$GPUS" =~ ^[12]$ ]] && [[ "$MTP" =~ ^(on|off)$ ]] && [[ "$SDMA" =~ ^(default|0)$ ]] || { echo "bad usage (see header)"; exit 2; }
[[ "$MKEY" =~ ^(27b|fn)$ ]] || { echo "bad usage: --model must be 27b or fn"; exit 2; }
[ $FBOK = 0 ] || { echo "bad usage: --fallback-ok is not used in this harness (no fallback, no retry)"; exit 2; }
MODEL=$(model_path "$MKEY") || exit 2
# Flash-Next MTP runs (fn + mtp on): NO fallback and no retry; a start failure or a rejected/missing MTP is recorded failed (load failure) and the sequence continues with the next run.
FNMTP=0; [ "$MKEY" = fn ] && [ "$MTP" = on ] && FNMTP=1
[ $FNMTP = 1 ] && [ $FBOK = 1 ] && { echo "bad usage: --fallback-ok is not allowed for Flash-Next MTP runs"; exit 2; }
RUN=$ON/$LABEL; EST=$(est_min "$LABEL"); CAP=$(cap_s "$LABEL")
SFLAGS=(--backend "$BACKEND" --gpus "$GPUS" --mtp "$MTP" --sdma "$SDMA" --alias "$ALIAS" --model "$MKEY")
if [ $DRY = 1 ]; then
  P=0; chk(){ [ -e "$1" ] && echo "[dry-run]   ok      $1" || { echo "[dry-run]   MISSING $1"; P=$((P+1)); }; }
  echo "[dry-run] ===== run $LABEL: backend=$BACKEND gpus=$GPUS mtp=$MTP sdma=$SDMA alias=$ALIAS est=${EST} min cap=$((CAP/60)) min (2x) folder=$RUN"
  echo "[dry-run] files referenced:"; for f in "$BENCH" "$GUARD" "$VRAM_SH" "$SNAP_SH" "$MODEL" "$ON/common.sh" "$ON/env_capture.sh" "$ON/start_llama.sh" "$ON/wait_llama.sh" "$ON/cells.sh" "$ON/watch.sh" "$ON/stop_llama.sh" "$ON/sampler.sh" "$ON/classify_run.sh"; do chk "$f"; done
  [ "$BACKEND" = hip ] && chk "$HIP_BINDIR/llama-server" || chk "$VK_BINDIR/llama-server"
  [ "$MTP" = on ] && { if [ -e "$SIDECAR" ]; then echo "[dry-run]   ok      $SIDECAR ($(stat -c %s "$SIDECAR") B; sha256 is checked by download_sidecar.sh)"; else echo "[dry-run]   PENDING $SIDECAR (not downloaded yet; run_all --execute downloads and verifies it before the first run; a real start aborts if it is missing)"; fi; }
  [ -e "$RUN" ] && { echo "[dry-run]   NOTE run folder already exists (a real run would abort 12): $RUN"; }
  echo "[dry-run] time rule: now=$(date -u +%FT%TZ); a start at now would end by cap at $(date -u -d @$(( $(date +%s) + CAP )) +%FT%TZ); deadline $(date -u -d @$DEADLINE_EPOCH +%FT%TZ) (real run: status skipped if start+cap+${STOP_MARGIN_S}s > deadline)"
  echo "[dry-run] cells in order: warmup $CELLS ; hang=${HANG_S}s watchdog every 30 s; cap kill at start+$((CAP/60)) min; exit trap always stops the server and writes status.txt last"
  echo "[dry-run] fallback: $([ $FBOK = 1 ] && echo 'if start fails (start_llama exit 13) or not healthy (wait exit 14/17) or MTP not active -> writes FALLBACK_NOMTP_ELIGIBLE; run_all then does ONE attempt with --no-mtp (label suffix -nomtp)' || echo none)"
  echo "[dry-run] --- env_capture"; "$ON/env_capture.sh" "$RUN" "$BACKEND" --model "$MKEY" --dry-run
  echo "[dry-run] --- start"; "$ON/start_llama.sh" "$RUN" "${SFLAGS[@]}" --dry-run || P=$((P+1))
  echo "[dry-run] --- wait"; "$ON/wait_llama.sh" "$RUN" 1260 --dry-run
  echo "[dry-run] --- cells"; for c in warmup $CELLS; do ALIAS="$ALIAS" "$ON/cells.sh" "$RUN" llama "$c" --dry-run || P=$((P+1)); done
  echo "[dry-run] --- stop"; "$ON/stop_llama.sh" "$RUN" --dry-run
  echo "[dry-run] ===== $LABEL: $P problem(s)"; [ $P = 0 ] && exit 0 || exit 1
fi
mkdir -p "$ON"
mkdir "$RUN" 2>/dev/null || { echo "ABORT: run folder $RUN already exists (fresh folder required)"; exit 12; }
START=$(date +%s); CAP_EPOCH=$((START+CAP))
OUTCOME=failed; REASON="run script ended before finishing"; WPID=""; SRC_STOP=""
note(){ echo "$*" >> "$RUN/run_notes.md"; }
# Flash-Next MTP runs only: no fallback; keep the relevant log lines and set the fixed reason text.
mtp_fail(){ { echo "# lines of server.log about mtp/speculative/draft/errors (first 60) and its last 25 lines, kept at $(ts)"; [ -f "$RUN/server.log" ] && { grep -a -n -iE 'mtp|speculative|draft|error|fail|unsupported|not supported|abort' "$RUN/server.log" | head -60 | cut -c1-300; echo '--- tail:'; tail -25 "$RUN/server.log" | cut -c1-300; } || echo 'no server.log'; } > "$RUN/mtp_log_lines.txt" 2>&1
  REASON="MTP load failure or rejection ($1; log lines kept in mtp_log_lines.txt)"; }
fb_elig(){ [ $FBOK = 1 ] && [ "$MTP" = on ] && { echo "$1" > "$RUN/FALLBACK_NOMTP_ELIGIBLE"; log_ev "$RUN" "fallback eligible: $1"; }; }
on_exit(){ local rc=$? j
  trap - EXIT TERM INT
  if [ -n "$WPID" ]; then
    if [ -e "$RUN/ABORT" ]; then for j in $(seq 1 150); do kill -0 $WPID 2>/dev/null || break; sleep 1; done; fi
    kill $WPID 2>/dev/null; wait $WPID 2>/dev/null
  fi
  if [ -f "$RUN/server.pid" ]; then
    "$ON/stop_llama.sh" "$RUN" > "$RUN/stop.out" 2>&1; SRC_STOP=$?
    log_ev "$RUN" "stop_llama.sh rc=$SRC_STOP"
    if [ "$SRC_STOP" != 0 ]; then OUTCOME=failed; REASON="$REASON; STOP FAILED rc=$SRC_STOP ($(tail -2 "$RUN/stop.out" | oneline)) -- night aborted"; night_abort "stop of $LABEL failed rc=$SRC_STOP: check GPUs/processes before anything else"; fi
  fi
  if [ ! -f "$RUN/server.pid" ] && [ -f "$RUN/launch_epoch.txt" ] && pgrep -x llama-server >/dev/null; then
    OUTCOME=failed; REASON="$REASON; UNMANAGED llama-server is running (launch attempted but no server.pid) -- night aborted"; night_abort "unmanaged llama-server after failed start of $LABEL: find and stop it by hand"; fi
  if [ -e "$RUN/ABORT" ] && [ "$OUTCOME" != skipped ]; then OUTCOME=failed; REASON="watchdog $(sed -n 's/^kind: //p' "$RUN/ABORT" | head -1): $(sed -n 's/^detail: //p' "$RUN/ABORT" | head -1); $REASON"; fi
  # ---- notes written from what server.log, the result rows and the memory sampler show (never from what was requested); rules live in classify_run.sh
  local cl; cl=$("$ON/classify_run.sh" "$RUN" "$MTP" "$OUTCOME" "$REASON" 2>>"$RUN/classify.err"); local clrc=$?
  if [ $clrc = 0 ] && [ "$(grep -c '^OUTCOME=' <<<"$cl")" = 1 ]; then OUTCOME=$(sed -n 's/^OUTCOME=//p' <<<"$cl"); REASON=$(sed -n 's/^REASON=//p' <<<"$cl" | head -1)
  elif [ "$OUTCOME" = ok ]; then OUTCOME=partial; REASON="classify_run.sh failed rc=$clrc (fail closed; see classify.err); $REASON"; fi
  local mr; mr=$(sed -n 's/^MEMREC=//p' <<<"$cl" | head -1); [ $clrc = 0 ] || mr=""; echo "memory record ($LABEL): ${mr:-incomplete (classify_run.sh gave no memory record)}"
  note ""; note "## Outcome ($(ts))"; note "status: $OUTCOME"; note "reason: $REASON"; [ -f "$RUN/cells_summary.txt" ] && { note "cells:"; sed 's/^/  /' "$RUN/cells_summary.txt" >> "$RUN/run_notes.md"; }
  log_ev "$RUN" "run end outcome=$OUTCOME (script rc=$rc)"
  [ "$OUTCOME" = failed ] && [ $rc != 0 ] && REASON="$REASON (script rc=$rc)"
  write_status "$RUN" "$OUTCOME" "$REASON"
  [ "$OUTCOME" = ok ] && exit 0 || exit 1; }
trap on_exit EXIT; trap 'exit 143' TERM; trap 'exit 130' INT
body(){
  { echo "# Run $LABEL"; echo; echo "- started: $(ts)  cap: $((CAP/60)) min (2 x $EST min estimate)  deadline: $(date -u -d @$DEADLINE_EPOCH +%FT%TZ)"
    echo "- config: backend=$BACKEND gpus=$GPUS mtp=$MTP sdma=$SDMA alias=$ALIAS model=$MODEL (key $MKEY)"; echo "- planned cells: warmup $CELLS"
    echo "- GPU performance level is left as found; the value is in env_capture.txt"
    echo "- unknowns resolved at run time and where they are recorded: Vulkan/HIP device index vs card -> vk_devices.txt, invariants.txt, device_resolution.txt (VRAM growth per card); MTP active -> device_resolution.txt + server.log; fit/OOM -> server.log, status"; echo; } > "$RUN/run_notes.md"
  log_ev "$RUN" "run start label=$LABEL cap_epoch=$CAP_EPOCH"
  if [ $((START+CAP+STOP_MARGIN_S)) -gt $DEADLINE_EPOCH ]; then OUTCOME=skipped; REASON="start + 2x estimate ($((CAP/60)) min) + ${STOP_MARGIN_S}s stop margin would pass the deadline"; return; fi
  [ -n "${GUARD_SINCE_UPTIME:-}" ] || export GUARD_SINCE_UPTIME=$(cut -d' ' -f1 /proc/uptime)
  "$ON/env_capture.sh" "$RUN" "$BACKEND" --model "$MKEY" >/dev/null 2>&1 || note "env_capture.sh returned non-zero"
  "$ON/start_llama.sh" "$RUN" "${SFLAGS[@]}" > "$RUN/start.out" 2>&1; local src=$?
  log_ev "$RUN" "start_llama.sh rc=$src"
  if [ $src != 0 ]; then REASON="start_llama.sh exit $src: $(tail -3 "$RUN/start.out" | oneline)"; [ $src = 13 ] && fb_elig "start failed (exit 13)"; [ $FNMTP = 1 ] && [ $src = 13 ] && mtp_fail "server did not start: $(tail -3 "$RUN/start.out" | oneline)"; return; fi
  export GUARD_SINCE_UPTIME=$(cat "$RUN/svm_base.txt")
  "$ON/watch.sh" "$RUN" llama "$CAP_EPOCH" >> "$RUN/watch.out" 2>&1 & WPID=$!
  "$ON/wait_llama.sh" "$RUN" 1260 > "$RUN/wait.out" 2>&1; local wrc=$?
  log_ev "$RUN" "wait_llama.sh rc=$wrc"
  case $wrc in
    0) ;;
    14) REASON="server died during load (wait exit 14): $(tail -3 "$RUN/wait.out" | oneline)"; fb_elig "server died during load"; [ $FNMTP = 1 ] && mtp_fail "server died during load, wait exit 14"; return;;
    17) REASON="not healthy: $(tail -1 "$RUN/health_poll.log" | oneline) (wait exit 17)"; fb_elig "not healthy"; [ $FNMTP = 1 ] && mtp_fail "server not healthy, wait exit 17"; return;;
    18) REASON="amdgpu ring/reset/lost line since launch (wait exit 18): $(tail -1 "$RUN/wait.out" | oneline)"; return;;
    19) REASON="MemAvailable < 4 GB while loading (wait exit 19)"; return;;
    20) REASON="thermal margin < 15 C or publisher invalid while loading (wait exit 20)"; return;;
    21) REASON="/props invariant mismatch (wait exit 21): $(tail -2 "$RUN/invariants.txt" | oneline)"; return;;
    *) REASON="wait_llama.sh exit $wrc"; return;;
  esac
  # --- unknowns recorded now that the model is loaded
  {
    echo "label=$LABEL backend=$BACKEND gpus=$GPUS mtp=$MTP sdma=$SDMA"
    python3 -I - "$(sed -n 's/^vram_mb_sysfs=//p' "$RUN/vram_before.txt")" "$(gpu_vram_mb)" "$GPUS" <<'PY'
import sys
b=sys.argv[1].split(); a=sys.argv[2].split(); n=int(sys.argv[3])
print("vram_before_mb (pci order GPU0=01:00.0 GPU1=02:00.0) =", b); print("vram_after_load_mb =", a)
if len(b)!=len(a) or not b: print("growth: unavailable"); sys.exit(0)
g=[int(x)-int(y) for x,y in zip(a,b)]; print("growth_mb =", g)
on=[i for i,v in enumerate(g) if v>4000]
print("model_loaded_on = " + (",".join("GPU%d"%i for i in on) if on else "none detected"))
print("expected = %d GPU(s); %s" % (n, "MATCH" if len(on)==n else "MISMATCH (see run_notes)"))
PY
    echo "--- invariants.txt env lines:"; grep -E '^(env:|HIP_VISIBLE_DEVICES|GGML_VK_VISIBLE_DEVICES|HSA_ENABLE_SDMA)' "$RUN/invariants.txt"
    [ -f "$RUN/vk_devices.txt" ] && { echo "--- vk_devices.txt:"; cat "$RUN/vk_devices.txt"; }
    echo "--- server.log device/mtp lines:"; grep -a -iE 'ggml_vulkan|ROCm[0-9]|Vulkan[0-9]|speculative|draft-mtp|mtp' "$RUN/server.log" | head -25 | cut -c1-240
  } > "$RUN/device_resolution.txt" 2>&1
  note "- healthy: $(cat "$RUN/healthy.time"); device resolution: $(grep -E '^(model_loaded_on|expected)' "$RUN/device_resolution.txt" | tr '\n' ' ')"
  if [ "$MTP" = on ]; then
    local ma; ma=$("$ON/classify_run.sh" --mtp-active "$RUN"); if [ $? != 0 ]; then REASON="MTP requested but the log does not show it active ($ma)"; fb_elig "MTP rejected/not active"; mtp_fail "$ma"; return; fi
  fi
  local done_list="" short="" fatal="" c crc
  "$ON/cells.sh" "$RUN" llama warmup > "$RUN/cells_warmup.out" 2>&1; crc=$?
  if [ $crc != 0 ]; then REASON="warm-up request failed (cells.sh exit $crc)"; return; fi
  for c in $CELLS; do
    kill -0 $WPID 2>/dev/null || { REASON="watchdog died before cell $c (fail closed)"; return; }
    [ -e "$RUN/ABORT" ] && break
    [ $(date +%s) -ge $CAP_EPOCH ] && { OUTCOME=failed; REASON="hard cap (2x estimate) reached before cell $c; cells complete:${done_list:- none}"; return; }
    log_ev "$RUN" "cell $c start"
    "$ON/cells.sh" "$RUN" llama "$c" > "$RUN/cells_$c.out" 2>&1; crc=$?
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
