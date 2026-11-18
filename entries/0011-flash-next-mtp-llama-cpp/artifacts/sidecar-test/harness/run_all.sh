#!/bin/bash
# run_all.sh --dry-run | --execute
# Sequencer for the Flash-Next MTP sidecar comparison (2026-11-18). Order: fn-vulkan-base, fn-vulkan-mtp, fn-hip-base, fn-hip-mtp. One server at a time, strictly sequential, same cells for all four.
# --execute first runs download_sidecar.sh --execute (anonymous download into models/, size + sha256 check against the Hugging Face listing; any failure or mismatch writes ABORT_NIGHT and every run is recorded 'skipped').
# Deadline = 6 h after this script started (computed here, exported to every child). Cut rule: a run is not started if start + 2 x its estimate + 300 s stop margin would pass the deadline; it is then recorded 'skipped'.
# Spacing: >= 900 s after the previous server start (marker $MARKER, old markers read-only incl. overnight-20261118/LAST_START) is waited out here AND enforced inside every start script.
# No fallback and no retry anywhere. A failed run (e.g. MTP load failure) is recorded failed and the sequence continues. ABORT_NIGHT (a server could not be stopped cleanly) skips everything after it.
# No earliest-start gate. SUMMARY.md = one line per run: label | status | reason.
source "$(dirname "$(readlink -f "$0")")/common.sh"
MODE=${1:-}; [ $# = 1 ] && { [ "$MODE" = --dry-run ] || [ "$MODE" = --execute ]; } || { echo "usage: run_all.sh --dry-run | --execute"; exit 2; }
DEADLINE_EPOCH=$(( $(date +%s) + DEADLINE_H * 3600 )); export DEADLINE_EPOCH     # 6 h after start; overrides anything inherited from the environment
ORDER=(fn-vulkan-base fn-vulkan-mtp fn-hip-base fn-hip-mtp)
script_of(){ case $1 in fn-vulkan-base) echo run_fn_vulkan_base.sh;; fn-vulkan-mtp) echo run_fn_vulkan_mtp.sh;; fn-hip-base) echo run_fn_hip_base.sh;; fn-hip-mtp) echo run_fn_hip_mtp.sh;; esac; }
if [ "$MODE" = --dry-run ]; then
  echo "[dry-run] run_all: order ${ORDER[*]}; deadline = start + ${DEADLINE_H} h (if started now: $(date -u -d @$DEADLINE_EPOCH +%FT%TZ)); spacing ${SPACING_S}s; no earliest-start gate"
  echo "[dry-run] ABORT_NIGHT now: $([ -e "$ON/ABORT_NIGHT" ] && echo PRESENT || echo absent); LAST_START marker $MARKER: $([ -e "$MARKER" ] && cat "$MARKER" || echo absent); old markers: $(for f in "${OLD_MARKERS[@]}"; do printf '%s=%s ' "$f" "$(cat "$f" 2>&1)"; done); spacing remaining now: $(spacing_remaining 2>&1) s"
  echo "[dry-run] simulated schedule if started now and every run takes exactly its estimate (a real run waits for the actual end + spacing):"
  t=$(date +%s); prev=0
  for l in "${ORDER[@]}"; do e=$(est_min $l); c=$(cap_s $l); r=$(spacing_remaining 2>/dev/null || echo 0); [ $prev = 0 ] && [ "$r" -gt 0 ] && t=$((t+r)); [ $prev -gt 0 ] && [ $t -lt $((prev+SPACING_S)) ] && t=$((prev+SPACING_S))
    echo "[dry-run]   $l start $(date -u -d @$t +%d\ %H:%MZ) est ${e} min -> expected end $(date -u -d @$((t+e*60)) +%d\ %H:%MZ); worst case (cap $((c/60)) min) $(date -u -d @$((t+c)) +%d\ %H:%MZ) $([ $((t+c+STOP_MARGIN_S)) -le $DEADLINE_EPOCH ] && echo 'fits before the deadline' || echo 'WOULD BE SKIPPED if earlier runs take their full estimate (past the deadline)')"
    prev=$t; t=$((t+e*60)); done
  PROB=0
  echo "[dry-run] ############ sidecar: $ON/download_sidecar.sh --dry-run"; "$ON/download_sidecar.sh" --dry-run; rc=$?; echo "[dry-run] ############ sidecar dry-run exit $rc"; [ $rc = 0 ] || PROB=$((PROB+1))
  for l in "${ORDER[@]}"; do s=$(script_of $l); echo "[dry-run] ############ $l: $ON/$s --dry-run"; "$ON/$s" --dry-run; rc=$?; echo "[dry-run] ############ $l dry-run exit $rc"; [ $rc = 0 ] || PROB=$((PROB+1)); done
  echo "[dry-run] no fallback and no retry for any run; a failed MTP load is recorded failed and the sequence continues"
  [ -f "$ON/ttft_table.py" ] || { echo "[dry-run] MISSING ttft_table.py"; PROB=$((PROB+1)); }
  echo "[dry-run] at the end: SUMMARY.md ($ON/SUMMARY.md) one line per run; then python3 -I ttft_table.py > $ON/TTFT_TABLE.txt (best effort)"
  echo "[dry-run] run_all total problems: $PROB"; [ $PROB = 0 ] && exit 0 || exit 1
fi
# ---------------- execute
mkdir -p "$ON"
exec 9>"$ON/.run_all.lock"; flock -n 9 || { echo "REFUSED: another run_all.sh holds $ON/.run_all.lock"; exit 3; }
[ -e "$ON/ABORT_NIGHT" ] && { echo "REFUSED: $ON/ABORT_NIGHT exists: $(tr '\n' ' ' < "$ON/ABORT_NIGHT")"; exit 3; }
export GUARD_SINCE_UPTIME=$(cut -d' ' -f1 /proc/uptime)
RL=(); RS=(); RR=()
add(){ RL+=("$1"); RS+=("$2"); RR+=("$(oneline <<<"$3")"); write_summary; }
write_summary(){ local i t="$ON/.SUMMARY.tmp.$$"
  { echo "# Flash-Next MTP sidecar run summary (written $(ts); deadline $(date -u -d @$DEADLINE_EPOCH +%FT%TZ))"; echo
    for i in "${!RL[@]}"; do echo "${RL[$i]} | ${RS[$i]} | ${RR[$i]}"; done
    [ -e "$ON/ABORT_NIGHT" ] && { echo; echo "ABORT_NIGHT: $(tr '\n' ' ' < "$ON/ABORT_NIGHT")"; }
    echo; echo "status words: ok = all planned cells complete (MTP runs: draft context created per the log and drafted and accepted tokens above zero); partial = ran, some cell rows missing/invalid, or MTP context created but zero drafted/accepted tokens; memory (VRAM/GTT per card) never changes a status, see the memory record line in each run_notes.md; failed = did not complete (absent status.txt also means failed); skipped = not started."; } > "$t" && mv -f "$t" "$ON/SUMMARY.md"; }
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
# sidecar: download + verify BEFORE any run; any failure aborts the night (all four runs skipped)
echo "$(ts) download_sidecar.sh --execute"
"$ON/download_sidecar.sh" --execute > "$ON/download_sidecar.log" 2>&1; drc=$?
tail -3 "$ON/download_sidecar.log"
[ $drc = 0 ] || night_abort "download_sidecar.sh exit $drc ($(tail -1 "$ON/download_sidecar.log" | oneline)); see $ON/download_sidecar.log"
do_run(){ local l=$1 s=$2; shift 2; local cap rem start_at rc st why
  cap=$(cap_s "$l")
  if [ -e "$ON/ABORT_NIGHT" ]; then skip_run "$l" "night aborted: $(tr '\n' ' ' < "$ON/ABORT_NIGHT" | cut -c1-200)"; return; fi
  rem=$(spacing_remaining) || { skip_run "$l" "spacing marker unreadable or not an integer (fail closed)"; return; }
  start_at=$(( $(date +%s) + rem ))
  if [ $((start_at + cap + STOP_MARGIN_S)) -gt $DEADLINE_EPOCH ]; then skip_run "$l" "start at $(date -u -d @$start_at +%d\ %H:%MZ) + 2x estimate ($((cap/60)) min) + ${STOP_MARGIN_S}s stop margin would pass the deadline $(date -u -d @$DEADLINE_EPOCH +%d\ %H:%MZ)"; return; fi
  while [ "$rem" -gt 0 ]; do echo "$(ts) $l: waiting ${rem}s for the 900 s spacing"; sleep $(( rem > 60 ? 60 : rem )); [ -e "$ON/ABORT_NIGHT" ] && { skip_run "$l" "night aborted while waiting"; return; }; rem=$(spacing_remaining) || { skip_run "$l" "spacing marker unreadable"; return; }; done
  if [ $(( $(date +%s) + cap + STOP_MARGIN_S )) -gt $DEADLINE_EPOCH ]; then skip_run "$l" "after the spacing wait, start + 2x estimate + stop margin would pass the deadline"; return; fi
  [ -e "$ON/$l" ] && { skip_run "$l" "run folder exists already"; return; }
  echo "$(ts) starting $l ($s $*) cap $((cap/60)) min"
  timeout --signal=TERM --kill-after=300 $((cap + 1800)) "$ON/$s" "$@" > "$ON/$l.console.log" 2>&1; rc=$?
  st=$(read_status "$ON/$l"); why=$(read_reason "$ON/$l")
  [ -f "$ON/$l/status.txt" ] || { st=failed; why="no status.txt written by the run script (exit $rc): absent status means failed"; }
  [ $rc = 124 ] && why="$why (run script killed by the sequencer timeout cap+30 min)"
  echo "$(ts) $l -> $st: $why"; echo "$(ts) $l $(grep -a '^memory record:' "$ON/$l/run_notes.md" 2>/dev/null | tail -1 || true)"; add "$l" "$st" "$why"; }
for l in "${ORDER[@]}"; do do_run "$l" "$(script_of "$l")"; done
exit 0
