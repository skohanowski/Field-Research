#!/bin/bash
# run_all.sh --dry-run | --execute
# Sequencer for the overnight benchmark night 2026-11-18. Order (owner decision): v27-1gpu, v27-2gpu, h27-1gpu, vllm-27b-tp2, h27-2gpu, then fn-vulkan-mtp, fn-hip-mtp (Flash-Next MTP, added last: never displace or delay the five; first to be skipped when time is short; NO fallback/retry for them). One server at a time, strictly sequential.
# Cut rules: a run (or fallback attempt) is not started if start + 2 x its estimate (+ 300 s stop margin) would pass 12:00 UTC; it is then recorded 'skipped'. Spacing: >= 900 s after the previous server start
# (marker $MARKER, old markers read-only) is waited out here AND enforced inside every start script. Vulkan runs try MTP; if the start fails or MTP is rejected the run script leaves
# FALLBACK_NOMTP_ELIGIBLE and this script makes ONE attempt with --no-mtp (label suffix -nomtp). No other retry anywhere. ABORT_NIGHT (a server could not be stopped cleanly) skips everything after it.
# --execute only runs between 2026-11-17T22:00:00Z and 2026-11-18T12:00:00Z (absolute epoch comparison) (fails closed on business-hours mistakes). SUMMARY.md = one line per run: label | status | reason.
source "$(dirname "$(readlink -f "$0")")/common.sh"
MODE=${1:-}; [ $# = 1 ] && { [ "$MODE" = --dry-run ] || [ "$MODE" = --execute ]; } || { echo "usage: run_all.sh --dry-run | --execute"; exit 2; }
ORDER=(v27-1gpu v27-2gpu h27-1gpu vllm-27b-tp2 h27-2gpu fn-vulkan-mtp fn-hip-mtp)
script_of(){ case $1 in v27-1gpu) echo run_v27_1gpu.sh;; v27-2gpu) echo run_v27_2gpu.sh;; h27-1gpu) echo run_h27_1gpu.sh;; vllm-27b-tp2) echo run_vllm_27b_tp2.sh;; h27-2gpu) echo run_h27_2gpu.sh;; fn-vulkan-mtp) echo run_fn_vulkan_mtp.sh;; fn-hip-mtp) echo run_fn_hip_mtp.sh;; esac; }
is_vulkan(){ case $1 in v27-1gpu|v27-2gpu) return 0;; *) return 1;; esac; }
if [ "$MODE" = --dry-run ]; then
  echo "[dry-run] run_all: order ${ORDER[*]}; deadline $(date -u -d @$DEADLINE_EPOCH +%FT%TZ); spacing ${SPACING_S}s; execute window $(date -u -d @$EARLIEST_EPOCH +%FT%TZ) .. deadline"
  echo "[dry-run] now=$(date -u +%FT%TZ): --execute would REFUSE now: $([ $(date +%s) -ge $EARLIEST_EPOCH ] && [ $(date +%s) -lt $DEADLINE_EPOCH ] && echo 'no, inside window' || echo 'yes, outside window')"
  echo "[dry-run] ABORT_NIGHT now: $([ -e "$ON/ABORT_NIGHT" ] && echo PRESENT || echo absent); LAST_START marker $MARKER: $([ -e "$MARKER" ] && cat "$MARKER" || echo absent); old markers: $(for f in "${OLD_MARKERS[@]}"; do printf '%s=%s ' "$f" "$(cat "$f" 2>&1)"; done)"
  echo "[dry-run] simulated schedule if started 2026-11-17 22:00Z and every run takes exactly its estimate (a real run waits for the actual end + spacing):"
  t=$(date -u -d '2026-11-17 22:00:00' +%s); prev=0
  for l in "${ORDER[@]}"; do e=$(est_min $l); c=$(cap_s $l); [ $prev -gt 0 ] && [ $t -lt $((prev+SPACING_S)) ] && t=$((prev+SPACING_S))
    echo "[dry-run]   $l start $(date -u -d @$t +%d\ %H:%MZ) est ${e} min -> expected end $(date -u -d @$((t+e*60)) +%d\ %H:%MZ); worst case (cap $((c/60)) min) $(date -u -d @$((t+c)) +%d\ %H:%MZ) $([ $((t+c+STOP_MARGIN_S)) -le $DEADLINE_EPOCH ] && echo 'fits before 12:00Z' || echo 'WOULD BE SKIPPED (past 12:00Z)')"
    prev=$t; t=$((t+e*60)); done
  PROB=0
  for l in "${ORDER[@]}"; do s=$(script_of $l); echo "[dry-run] ############ $l: $ON/$s --dry-run"; "$ON/$s" --dry-run; rc=$?; echo "[dry-run] ############ $l dry-run exit $rc"; [ $rc = 0 ] || PROB=$((PROB+1)); done
  for s in run_v27_1gpu.sh run_v27_2gpu.sh; do echo "[dry-run] ############ fallback $s --no-mtp --dry-run"; "$ON/$s" --no-mtp --dry-run; rc=$?; echo "[dry-run] ############ fallback dry-run exit $rc"; [ $rc = 0 ] || PROB=$((PROB+1)); done
  echo "[dry-run] fn-vulkan-mtp and fn-hip-mtp (Flash-Next, draft-mtp, 5 cells): NO fallback and no retry; a failed start or rejected MTP is recorded failed with reason 'MTP not supported or rejected'"
  [ -x "$ON/ttft_table.py" ] || [ -f "$ON/ttft_table.py" ] || { echo "[dry-run] MISSING ttft_table.py"; PROB=$((PROB+1)); }
  echo "[dry-run] at the end: SUMMARY.md ($ON/SUMMARY.md) one line per run; then python3 -I ttft_table.py > $ON/TTFT_TABLE.txt (best effort)"
  echo "[dry-run] run_all total problems: $PROB"; [ $PROB = 0 ] && exit 0 || exit 1
fi
# ---------------- execute
NOW=$(date +%s)
{ [ $NOW -ge $EARLIEST_EPOCH ] && [ $NOW -lt $DEADLINE_EPOCH ]; } || { echo "REFUSED: --execute only between $(date -u -d @$EARLIEST_EPOCH +%FT%TZ) and $(date -u -d @$DEADLINE_EPOCH +%FT%TZ) (now $(date -u +%FT%TZ))"; exit 3; }
mkdir -p "$ON"
exec 9>"$ON/.run_all.lock"; flock -n 9 || { echo "REFUSED: another run_all.sh holds $ON/.run_all.lock"; exit 3; }
[ -e "$ON/ABORT_NIGHT" ] && { echo "REFUSED: $ON/ABORT_NIGHT exists: $(tr '\n' ' ' < "$ON/ABORT_NIGHT")"; exit 3; }
export GUARD_SINCE_UPTIME=$(cut -d' ' -f1 /proc/uptime)
RL=(); RS=(); RR=()
add(){ RL+=("$1"); RS+=("$2"); RR+=("$(oneline <<<"$3")"); write_summary; }
write_summary(){ local i t="$ON/.SUMMARY.tmp.$$"
  { echo "# Overnight run summary 2026-11-18 (written $(ts); deadline $(date -u -d @$DEADLINE_EPOCH +%FT%TZ))"; echo
    for i in "${!RL[@]}"; do echo "${RL[$i]} | ${RS[$i]} | ${RR[$i]}"; done
    [ -e "$ON/ABORT_NIGHT" ] && { echo; echo "ABORT_NIGHT: $(tr '\n' ' ' < "$ON/ABORT_NIGHT")"; }
    echo; echo "status words: ok = all planned cells complete; partial = ran, some cell rows missing/invalid; failed = did not complete (absent status.txt also means failed); skipped = not started."; } > "$t" && mv -f "$t" "$ON/SUMMARY.md"; }
skip_run(){ local l=$1 r=$2
  if [ -e "$ON/$l" ]; then add "$l" skipped "$r (run folder already exists, earlier result kept: $(read_status "$ON/$l"))"; return; fi
  mkdir -p "$ON/$l"; write_status "$ON/$l" skipped "$r"; add "$l" skipped "$r"; }
finish_trap(){ local l i seen
  trap - EXIT TERM INT
  for l in "${ORDER[@]}"; do seen=0; for i in "${RL[@]}"; do [ "$i" = "$l" ] && seen=1; done; [ $seen = 1 ] || skip_run "$l" "sequencer ended before this run was reached"; done
  write_summary
  python3 -I "$ON/ttft_table.py" > "$ON/TTFT_TABLE.txt" 2>&1 || true
  echo "run_all finished $(ts); see $ON/SUMMARY.md"; }
trap finish_trap EXIT; trap 'exit 143' TERM; trap 'exit 130' INT
# do_run LABEL SCRIPT [ARGS...]  -> sets LAST_STATUS
do_run(){ local l=$1 s=$2; shift 2; local cap rem start_at rc st why
  LAST_STATUS=skipped; cap=$(cap_s "$l")
  if [ -e "$ON/ABORT_NIGHT" ]; then skip_run "$l" "night aborted: $(tr '\n' ' ' < "$ON/ABORT_NIGHT" | cut -c1-200)"; return; fi
  rem=$(spacing_remaining) || { skip_run "$l" "spacing marker unreadable or not an integer (fail closed)"; return; }
  start_at=$(( $(date +%s) + rem ))
  if [ $((start_at + cap + STOP_MARGIN_S)) -gt $DEADLINE_EPOCH ]; then skip_run "$l" "start at $(date -u -d @$start_at +%d\ %H:%MZ) + 2x estimate ($((cap/60)) min) + ${STOP_MARGIN_S}s stop margin would pass 12:00Z"; return; fi
  while [ "$rem" -gt 0 ]; do echo "$(ts) $l: waiting ${rem}s for the 900 s spacing"; sleep $(( rem > 60 ? 60 : rem )); [ -e "$ON/ABORT_NIGHT" ] && { skip_run "$l" "night aborted while waiting"; return; }; rem=$(spacing_remaining) || { skip_run "$l" "spacing marker unreadable"; return; }; done
  if [ $(( $(date +%s) + cap + STOP_MARGIN_S )) -gt $DEADLINE_EPOCH ]; then skip_run "$l" "after the spacing wait, start + 2x estimate + stop margin would pass 12:00Z"; return; fi
  [ -e "$ON/$l" ] && { skip_run "$l" "run folder exists already"; return; }
  echo "$(ts) starting $l ($s $*) cap $((cap/60)) min"
  timeout --signal=TERM --kill-after=300 $((cap + 1800)) "$ON/$s" "$@" > "$ON/$l.console.log" 2>&1; rc=$?
  st=$(read_status "$ON/$l"); why=$(read_reason "$ON/$l")
  [ -f "$ON/$l/status.txt" ] || { st=failed; why="no status.txt written by the run script (exit $rc): absent status means failed"; }
  [ $rc = 124 ] && why="$why (run script killed by the sequencer timeout cap+30 min)"
  echo "$(ts) $l -> $st: $why"; add "$l" "$st" "$why"; LAST_STATUS=$st; }
for l in "${ORDER[@]}"; do
  do_run "$l" "$(script_of "$l")"
  if is_vulkan "$l" && [ "$LAST_STATUS" = failed ] && [ -f "$ON/$l/FALLBACK_NOMTP_ELIGIBLE" ]; then
    echo "$(ts) $l: MTP start/rejection failure ($(cat "$ON/$l/FALLBACK_NOMTP_ELIGIBLE")): ONE fallback attempt without MTP"
    do_run "$l-nomtp" "$(script_of "$l")" --no-mtp
  fi
done
exit 0
