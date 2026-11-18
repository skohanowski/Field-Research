#!/bin/bash
# common.sh -- sourced by every script in this folder. Constants, safety helpers, status writer.
# Everything written lives under $ON. Everything else under $WORK is read-only (called, never edited).
ON=$RESULTS
PW=$WORK
GUARD=$ON/guard_on.sh                       # copy of $PW/vllm/guard.sh (see header of that file for the one change)
SPACING_S=900                               # >= 900 s between server starts
HANG_S=${HANG_S:-300}                       # no completed progress for this long while a cell is running => hang
LOAD_STALL_S=${LOAD_STALL_S:-600}           # no server.log growth for this long while loading and not healthy => failed
DEADLINE_EPOCH=$(date -u -d '2026-11-18 12:00:00' +%s)
EARLIEST_EPOCH=$(date -u -d '2026-11-17 22:00:00' +%s)   # run_all --execute refuses before this (absolute epoch; 4pm Central 2026-11-17)
MARKER=$ON/LAST_START                       # the only marker this folder writes
OLD_MARKERS=("$PW/arms/LAST_START" "$PW/flashnext/LAST_START_C2" "$PW/matrix-20261109/LAST_START")   # read only
HIP_BINDIR=$PW/llama.cpp-quality/build/bin
VK_BINDIR=$PW/llama.cpp-vulkan/build/bin
M27=$MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf
FNM=$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf   # Flash-Next IQ3_XXS (4 shards), same path as cmdline.txt of RES/matrix-20261109/vulkan and sdma0/AXS
VLLM_MODEL_DIR=$MODEL_DIR_VLLM
BENCH=$PW/bench/bench_conc.py
VRAM_SH=$PW/phaseD/vram.sh
SNAP_SH=$PW/phaseD/snap.sh
VLLM_CONT=vllm-v031
LLAMA_PORT=8400
VLLM_PORT=8300
VLLM_ALIAS=local-qwen-3.8-27b
POWER_IDLE_W=50
STOP_MARGIN_S=300                           # extra time reserved after the cap for the stop/idle checks when applying the 12:00 rule
export PYTHONDONTWRITEBYTECODE=1          # never write .pyc into the read-only perf-work/bench folder

ts(){ date -u +%FT%TZ; }
base_label(){ echo "${1%-nomtp}"; }
# estimates in minutes (overnight plan section 3); hard cap = 2x
est_min(){ case "$(base_label "$1")" in v27-1gpu) echo 55;; v27-2gpu) echo 50;; h27-1gpu) echo 45;; vllm-27b-tp2) echo 45;; h27-2gpu) echo 50;; fn-vulkan-mtp) echo 48;; fn-hip-mtp) echo 48;; *) echo 100000;; esac; }
# model_path KEY -> model file for --model KEY (27b = default, fn = Flash-Next IQ3_XXS); unknown key => failure (fail closed)
model_path(){ case ${1:-27b} in 27b) echo "$M27";; fn) echo "$FNM";; *) return 1;; esac; }
cap_s(){ echo $(( $(est_min "$1") * 2 * 60 )); }
log_ev(){ local d=$1; shift; echo "$(ts) $*" >> "$d/timeline.log"; }
oneline(){ tr '\n\r\t' '   ' | sed 's/  */ /g; s/^ //; s/ $//' | cut -c1-600; }

# docker listing, read only: plain docker first (user is in the docker group), then sudo -n docker ps (what the wrappers use)
dk_ps(){ docker ps --format '{{.Names}} {{.Image}}' 2>/dev/null || sudo -n docker ps --format '{{.Names}} {{.Image}}' 2>/dev/null; }

# assert_one_server: 0 = nothing up. 1 = something is up (reason on stderr). 3 = cannot tell (fail closed).
assert_one_server(){
  local p c rc
  p=$(pgrep -x llama-server | tr '\n' ' '); [ -z "$p" ] || { echo "llama-server running: pid $p" >&2; return 1; }
  p=$(pgrep -f 'vllm serve|vllm\.entrypoints' | tr '\n' ' '); [ -z "$p" ] || { echo "vLLM server process running: pid $p" >&2; return 1; }
  c=$(dk_ps); rc=$?
  [ $rc = 0 ] || { echo "cannot list containers (docker ps failed with and without sudo -n): fail closed" >&2; return 3; }
  if grep -qiE 'vllm|llama|rdna' <<<"$c"; then echo "container up: $(oneline <<<"$c")" >&2; return 1; fi
  ss -ltn 2>/dev/null | grep -qE ":($LLAMA_PORT|$VLLM_PORT)\b" && { echo "something already listens on port $LLAMA_PORT or $VLLM_PORT" >&2; return 1; }
  return 0; }

# last server start epoch over the old markers (read only) and our own marker. Non-integer content => error (fail closed).
last_start_epoch(){ local f v last=0
  for f in "${OLD_MARKERS[@]}" "$MARKER"; do [ -f "$f" ] || continue
    v=$(tr -d '[:space:]' < "$f"); [[ "$v" =~ ^[0-9]+$ ]] || { echo "BAD_MARKER:$f" >&2; return 1; }
    [ "$v" -gt "$last" ] && last=$v; done; echo "$last"; }
spacing_remaining(){ local l r; l=$(last_start_epoch) || return 1; r=$(( l + SPACING_S - $(date +%s) )); [ $r -lt 0 ] && r=0; echo $r; }

# GPU facts without sudo: sysfs vram (MiB, PCI order) and publisher power (W). "unavailable" instead of a guess.
gpu_vram_mb(){ local c d v out=()
  for d in $(for c in /sys/class/drm/card?/device; do [ -r "$c/mem_info_vram_used" ] && echo "$(basename "$(readlink -f "$c")") $c"; done | sort | awk '{print $2}'); do
    v=$(cat "$d/mem_info_vram_used" 2>/dev/null); out+=("${v:+$((v/1048576))}"); done
  [ ${#out[@]} -gt 0 ] && echo "${out[*]}" || echo unavailable; }
gpu_power_w(){ curl -s -m 5 localhost:9310/temps | python3 -I -c '
import json,sys
try:
    d=json.load(sys.stdin); g=sorted(d["gpus"],key=lambda x:x["pci"]); print(" ".join(str(int(round(float(x["power_w"])))) for x in g))
except Exception: sys.exit(3)' 2>/dev/null || echo unavailable; }
# gpus_idle: 0 idle (< POWER_IDLE_W each), 1 not idle, 2 unavailable (recorded, not fatal, per owner decision for failing reads)
gpus_idle(){ local p w; p=$(gpu_power_w); [ "$p" = unavailable ] && return 2
  for w in $p; do [ "$w" -lt $POWER_IDLE_W ] || return 1; done; return 0; }

# write_status DIR STATUS REASON  -- atomic; status is one of ok|failed|partial|skipped; this is always the LAST write of a run
write_status(){ local d=$1 s=$2 r t; r=$(oneline <<<"$3")
  case $s in ok|failed|partial|skipped) ;; *) r="invalid status '$s' ($r)"; s=failed;; esac
  t="$d/.status.tmp.$$"
  { echo "status: $s"; echo "reason: $r"; echo "label: $(basename "$d")"; echo "written_utc: $(ts)"; } > "$t" && mv -f "$t" "$d/status.txt"; }
read_status(){ local f=$1/status.txt s; [ -f "$f" ] || { echo "failed"; return; }
  s=$(sed -n 's/^status: //p' "$f" | head -1); case $s in ok|failed|partial|skipped) echo "$s";; *) echo failed;; esac; }
read_reason(){ local f=$1/status.txt; if [ -f "$f" ]; then sed -n 's/^reason: //p' "$f" | head -1; else echo "no status.txt (absent status means failed)"; fi; }

# night_abort REASON : stop the whole night (nothing else starts)
night_abort(){ { echo "ABORT_NIGHT $(ts)"; echo "$1"; } > "$ON/ABORT_NIGHT.tmp.$$" && mv -f "$ON/ABORT_NIGHT.tmp.$$" "$ON/ABORT_NIGHT"; }

# vk_map: lines "<vulkan index> <pci bus> <device name>" from vulkaninfo (read-only enumeration)
vk_map(){ vulkaninfo 2>/dev/null | python3 -I -c '
import re,sys
cur=None; d={}
for l in sys.stdin:
    m=re.match(r"^GPU(\d+):",l)
    if m: cur=int(m.group(1)); d.setdefault(cur,{}); continue
    if cur is None: continue
    m=re.match(r"\s*deviceName\s*=\s*(.*)",l)
    if m: d[cur]["name"]=m.group(1).strip()
    m=re.match(r"\s*pciBus\s*=\s*(\d+)",l)
    if m: d[cur]["bus"]=int(m.group(1))
for k in sorted(d): print(k, d[k].get("bus","-"), d[k].get("name","?"))'; }
# vk_index_for_bus MAPFILE_TEXT BUS -> index of the V620 RADV device on that PCI bus
vk_index_for_bus(){ awk -v b="$2" '$2==b && /V620/ {print $1; exit}' <<<"$1"; }
