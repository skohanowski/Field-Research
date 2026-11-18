#!/bin/bash
# common.sh -- sourced by every script in this folder. Constants, safety helpers, status writer.
# Everything written lives under $ON (fn-mtp-sidecar-20261118). Everything else under $PERF_WORK, including the old overnight-20261118 folder, is read-only (called or read, never edited).
ON=$SIDECAR_RUN_DIR
PW=$PERF_WORK
GUARD=$ON/guard_on.sh                       # copy of $PW/vllm/guard.sh (see header of that file for the one change)
OLD_ON=$PW/results/overnight-20261118       # read only: its LAST_START marker counts for the 900 s spacing
SPACING_S=900                               # >= 900 s between server starts
HANG_S=${HANG_S:-300}                       # no completed progress for this long while a cell is running => hang
LOAD_STALL_S=${LOAD_STALL_S:-600}           # no server.log growth for this long while loading and not healthy => failed
# Deadline = 6 h after the sequencer started. run_all.sh --execute computes it once, exports it, and every child script inherits it. A script run on its own (dry-run, debugging) gets now + 6 h.
# Non-integer or empty value => fail closed (exit 2).
DEADLINE_EPOCH=${DEADLINE_EPOCH:-$(( $(date +%s) + 21600 ))}
[[ "$DEADLINE_EPOCH" =~ ^[0-9]+$ ]] || { echo "bad DEADLINE_EPOCH '$DEADLINE_EPOCH'" >&2; exit 2; }
DEADLINE_H=6
MARKER=$ON/LAST_START                       # the only marker this folder writes
OLD_MARKERS=("$PW/arms/LAST_START" "$PW/flashnext/LAST_START_C2" "$PW/matrix-20261109/LAST_START" "$OLD_ON/LAST_START")   # read only (the last one: the 2026-11-17/18 night)
HIP_BINDIR=$PW/llama.cpp-quality/build/bin
VK_BINDIR=$PW/llama.cpp-vulkan/build/bin
M27=$MODEL_ROOT/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf
SIDECAR_FILE=mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf
SIDECAR=$ON/models/$SIDECAR_FILE            # MTP head (self-contained Q4_K_M), downloaded by download_sidecar.sh; NOT in $MODEL_ROOT
SIDECAR_BYTES=2786204800                    # size and sha256 listed by Hugging Face for unsloth/Qwen3.8-Flash-Next-GGUF MTP/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf (re-checked live by download_sidecar.sh)
SIDECAR_SHA256=8087dbb39fc73f79ac069b1debe4069a44b73ada900c8bd761569d43a5a90231
FNM=$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf   # Flash-Next IQ3_XXS (4 shards), same path as cmdline.txt of RES/matrix-20261109/vulkan and sdma0/AXS
VLLM_MODEL_DIR=$MODEL_ROOT/vllm/Qwen3.8-27B-GPTQ-4bit
BENCH=$PW/bench/bench_conc.py
VRAM_SH=$PW/phaseD/vram.sh
SNAP_SH=$PW/phaseD/snap.sh
VLLM_CONT=vllm-v031
LLAMA_PORT=8400
VLLM_PORT=8300
VLLM_ALIAS=local-qwen-3.8-27b
POWER_IDLE_W=50
STOP_MARGIN_S=300                           # extra time reserved after the cap for the stop/idle checks when applying the deadline rule
export PYTHONDONTWRITEBYTECODE=1          # never write .pyc into the read-only perf-work/bench folder

ts(){ date -u +%FT%TZ; }
base_label(){ echo "${1%-nomtp}"; }
# estimates in minutes (same 48 min as the old Flash-Next runs, see PLAN.md); hard cap = 2x
est_min(){ case "$(base_label "$1")" in fn-vulkan-base|fn-vulkan-mtp|fn-hip-base|fn-hip-mtp) echo 48;; *) echo 100000;; esac; }
# model_path KEY -> model file for --model KEY (27b = default, fn = Flash-Next IQ3_XXS); unknown key => failure (fail closed)
model_path(){ case ${1:-fn} in 27b) echo "$M27";; fn) echo "$FNM";; *) return 1;; esac; }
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
# GTT (system memory mapped for the GPU): sysfs mem_info_gtt_used per card in MiB, PCI order like gpu_vram_mb.
# Any unreadable or non-numeric card makes the whole answer "unavailable" (fail closed: a missing signal is never read as zero).
COVER_S=120                                 # sampler coverage: first sample within COVER_S of launch, no gap longer than COVER_S, last sample within COVER_S of the server stop (else the memory record is incomplete; it never changes a status)
gpu_sysfs_mb(){ local f=$1 c d v out=() bad=0   # f = mem_info_vram_total | mem_info_gtt_used | mem_info_gtt_total
  for d in $(for c in /sys/class/drm/card?/device; do [ -r "$c/mem_info_vram_used" ] && echo "$(basename "$(readlink -f "$c")") $c"; done | sort | awk '{print $2}'); do
    v=$(cat "$d/$f" 2>/dev/null); [[ "$v" =~ ^[0-9]+$ ]] || { bad=1; break; }; out+=("$((v/1048576))"); done
  [ $bad = 0 ] && [ ${#out[@]} -gt 0 ] && echo "${out[*]}" || echo unavailable; }
gpu_gtt_mb(){ gpu_sysfs_mb mem_info_gtt_used; }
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
