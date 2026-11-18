#!/bin/bash
# start_llama.sh RUNDIR --backend hip|vulkan --gpus 1|2 --mtp on|off --sdma default|0 --alias NAME [--model 27b|fn] [--dry-run]
# --model fn (default 27b): Flash-Next IQ3_XXS with the flags of the 2026-11-09 Vulkan / 2026-11-10 HIP SDMA-off matrix runs (RES/matrix-20261109/vulkan/cmdline.txt, RES/matrix-20261109/sdma0/AXS/cmdline.txt):
#   --lazy-mode on --load-mode none after the split flags, NO '-fit off'; only the speculative setting differs (draft-mtp when --mtp on).
# Copy of arms/start_arm.sh (HIP, arm A27) and matrix-20261109/start_axs_vulkan.sh (Vulkan), generalised to the 27B, 1 or 2 GPUs, MTP on/off, SDMA env.
# Differences from the originals: model fixed to the 27B Q4_K_XL; Vulkan device indices resolved at run time from vulkaninfo (PCI bus), not hard-coded;
# one-server check also covers vLLM processes/containers; marker file is $MARKER (old markers are read, never written); RUNDIR is the run folder itself.
# Exit codes as the originals: 2 missing file/binary/usage, 9 a server is up, 10 guard failed, 12 server.pid exists, 13 launch failed, 14 device list wrong, 15 spacing/marker.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; RD=""; BACKEND=""; GPUS=""; MTP=""; SDMA=""; ALIAS=""; MKEY=27b
while [ $# -gt 0 ]; do case $1 in
  --dry-run) DRY=1;; --backend) BACKEND=$2; shift;; --gpus) GPUS=$2; shift;; --mtp) MTP=$2; shift;; --sdma) SDMA=$2; shift;; --alias) ALIAS=$2; shift;; --model) MKEY=$2; shift;;
  -*) echo "unknown option $1"; exit 2;; *) RD=$1;; esac; shift; done
[ -n "$RD" ] && [ -n "$ALIAS" ] && [[ "$BACKEND" =~ ^(hip|vulkan)$ ]] && [[ "$GPUS" =~ ^[12]$ ]] && [[ "$MTP" =~ ^(on|off)$ ]] && [[ "$SDMA" =~ ^(default|0)$ ]] && [[ "$MKEY" =~ ^(27b|fn)$ ]] || { echo "usage: start_llama.sh RUNDIR --backend hip|vulkan --gpus 1|2 --mtp on|off --sdma default|0 --alias NAME [--model 27b|fn] [--dry-run]"; exit 2; }
MODEL=$(model_path "$MKEY") || { echo "ABORT: unknown model key $MKEY"; exit 2; }
D=$RD
if [ "$BACKEND" = hip ]; then BINDIR=$HIP_BINDIR; SRC=$PW/llama.cpp-quality; else BINDIR=$VK_BINDIR; SRC=$PW/llama.cpp-vulkan; fi
BIN=$BINDIR/llama-server
COMMON=(--host 0.0.0.0 --port $LLAMA_PORT -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on
        --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja
        --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4)
[ -f "$MODEL" ] || { echo "ABORT: model file missing: $MODEL"; exit 2; }
if [ "$MKEY" = fn ]; then for n in 1 2 3 4; do [ -f "${MODEL/-00001-of/-0000$n-of}" ] || { echo "ABORT: Flash-Next shard $n of 4 missing"; exit 2; }; done; fi
[ -x "$BIN" ] || { echo "ABORT: binary missing: $BIN"; exit 2; }
[ -x "$GUARD" ] && [ -x "$VRAM_SH" ] || { echo "ABORT: guard or vram.sh missing"; exit 2; }
# MTP on: draft-mtp with the separate self-contained head passed via -md (the Flash-Next GGUF has no MTP layers). MTP off: NO speculative flags at all (not even --spec-type none).
if [ "$MTP" = on ]; then SPEC=(--spec-type draft-mtp --spec-draft-n-max 3 -md "$SIDECAR"); else SPEC=(); fi
if [ "$MTP" = on ] && [ $DRY = 0 ]; then
  [ -f "$SIDECAR" ] || { echo "ABORT: MTP sidecar missing: $SIDECAR (run download_sidecar.sh --execute)"; exit 2; }
  [ "$(stat -c %s "$SIDECAR")" = "$SIDECAR_BYTES" ] || { echo "ABORT: MTP sidecar size $(stat -c %s "$SIDECAR") != $SIDECAR_BYTES"; exit 2; }
fi
# device selection
VKMAP=""; ENVV=(env "LD_LIBRARY_PATH=$BINDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}")
if [ "$BACKEND" = hip ]; then
  [ "$GPUS" = 1 ] && HIPDEV=1 || HIPDEV=0,1          # arm A27: HIP_VISIBLE_DEVICES=1 (GPU1); 2 GPUs: 0,1 as the AXS arms
  ENVV+=("HIP_VISIBLE_DEVICES=$HIPDEV"); [ "$SDMA" = 0 ] && ENVV+=("HSA_ENABLE_SDMA=0")
  DEVF=()
else
  VKMAP=$(vk_map); [ -n "$VKMAP" ] || { echo "ABORT: vulkaninfo produced no device map"; exit 14; }
  if [ "$GPUS" = 1 ]; then I1=$(vk_index_for_bus "$VKMAP" 2); [ -n "$I1" ] || { echo "ABORT: no V620 RADV device on PCI bus 2 in vulkaninfo:"; echo "$VKMAP"; exit 14; }
    VKDEV=$I1; DEVF=(-dev Vulkan0)
  else I0=$(vk_index_for_bus "$VKMAP" 1); I1=$(vk_index_for_bus "$VKMAP" 2); [ -n "$I0" ] && [ -n "$I1" ] || { echo "ABORT: V620 devices on PCI bus 1 and 2 not both found:"; echo "$VKMAP"; exit 14; }
    VKDEV=$I0,$I1; DEVF=(-dev Vulkan0,Vulkan1); fi
  ENVV+=("GGML_VK_VISIBLE_DEVICES=$VKDEV")
fi
SPLIT=(); [ "$GPUS" = 2 ] && SPLIT=(--split-mode layer --tensor-split 1,1)
if [ "$MKEY" = fn ]; then ARMF=(--alias "$ALIAS" "${DEVF[@]}" -ngl 99 "${SPLIT[@]}" --lazy-mode on --load-mode none "${SPEC[@]}")   # order and flags as the matrix cmdline.txt files
else ARMF=(--alias "$ALIAS" "${DEVF[@]}" -ngl 99 "${SPLIT[@]}" -fit off "${SPEC[@]}"); fi
CMD=("$BIN" -m "$MODEL" "${ARMF[@]}" "${COMMON[@]}")
if [ $DRY = 1 ]; then
  echo "[dry-run] start_llama: backend=$BACKEND gpus=$GPUS mtp=$MTP sdma=$SDMA alias=$ALIAS RUNDIR=$D (nothing executed, no files created)"
  echo "[dry-run] exists: model[$MKEY] $MODEL ($(stat -c %s "$MODEL") B first file), binary $BIN, guard $GUARD, vram.sh $VRAM_SH"
  [ "$BACKEND" = vulkan ] && { echo "[dry-run] vulkaninfo map (idx bus name) resolved now:"; sed 's/^/[dry-run]   /' <<<"$VKMAP"; echo "[dry-run] chosen GGML_VK_VISIBLE_DEVICES=$VKDEV ; -dev ${DEVF[1]}"; }
  [ "$MTP" = on ] && echo "[dry-run] sidecar $SIDECAR: $([ -f "$SIDECAR" ] && stat -c '%s bytes' "$SIDECAR" || echo 'NOT DOWNLOADED YET (download_sidecar.sh --execute runs first in run_all --execute)'); expected $SIDECAR_BYTES bytes sha256 $SIDECAR_SHA256"
  [ "$MTP" = on ] && echo "[dry-run] draft-mtp string present in $(ls "$BINDIR"/libllama-common.so.* 2>/dev/null | head -1): $(grep -c -a 'draft-mtp' "$BINDIR"/libllama-common.so.0.* 2>/dev/null | head -1)"
  echo "[dry-run] check: assert_one_server (no llama-server, no vLLM process/container, ports $LLAMA_PORT/$VLLM_PORT free) -> abort(9); now: $(assert_one_server 2>&1 && echo none-up)"
  echo "[dry-run] check: $D/server.pid must not exist -> abort(12)"
  echo "[dry-run] check: >=$SPACING_S s since max(${OLD_MARKERS[*]} $MARKER) -> abort(15); non-integer marker -> abort(15); now remaining: $(spacing_remaining 2>&1) s"
  [ "$BACKEND" = vulkan ] && { printf '[dry-run] device check: '; printf ' %q' "${ENVV[@]}" "$BIN" "${DEVF[@]}" --list-devices; echo; echo "[dry-run]   must list exactly $GPUS x 'Radeon Pro V620 (RADV NAVI21)' and no llvmpipe -> abort(14)"; }
  echo "[dry-run] run: GUARD_SINCE_UPTIME=<run start uptime> $GUARD ; abort(10) on failure -> $D/guard_before.txt"
  echo "[dry-run] record: vram_before.txt (incl. pre-start vram_mb_sysfs and gtt_mb_sysfs for the memory record) meminfo_at_launch.txt sda_base.txt svm_base.txt launch_epoch.txt start.time server.pid cmdline.txt invariants.txt alias.txt; writes $MARKER"
  printf '[dry-run] launch: setsid nohup'; printf ' %q' "${ENVV[@]}" "${CMD[@]}"; printf ' > %q 2>&1 < /dev/null &\n' "$D/server.log"
  echo "[dry-run] then: $ON/sampler.sh $D/sampler.log $D llama PID   (30 s sampler)"
  exit 0
fi
assert_one_server || { echo "ABORT: a server is up or cannot be excluded"; exit 9; }
[ -e "$D/server.pid" ] && { echo "ABORT: $D/server.pid exists; use a fresh run folder"; exit 12; }
mkdir -p "$D"
rem=$(spacing_remaining) || { echo "ABORT: marker problem"; exit 15; }
[ "$rem" = 0 ] || { echo "ABORT: $rem s still needed since the previous server start (need $SPACING_S)"; exit 15; }
if [ "$BACKEND" = vulkan ]; then
  DL=$("${ENVV[@]}" "$BIN" "${DEVF[@]}" --list-devices 2>&1)
  [ "$(grep -c 'Radeon Pro V620 (RADV NAVI21)' <<<"$DL")" = "$GPUS" ] && ! grep -qi llvmpipe <<<"$DL" || { echo "ABORT: device list is not exactly $GPUS V620 RADV device(s):"; echo "$DL"; exit 14; }
  { echo "vulkaninfo map (idx bus name):"; echo "$VKMAP"; echo "GGML_VK_VISIBLE_DEVICES=$VKDEV -dev ${DEVF[1]}"; echo "--list-devices:"; echo "$DL"; } > "$D/vk_devices.txt"
fi
g=$("$GUARD"); rc=$?; echo "$g" > "$D/guard_before.txt"; echo "$g"
[ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL rc=$rc"; exit 10; }
{ echo "vram_mb_sysfs=$(gpu_vram_mb)"; echo "gtt_mb_sysfs=$(gpu_gtt_mb)"; echo "vram_total_mb_sysfs=$(gpu_sysfs_mb mem_info_vram_total)"; echo "gtt_total_mb_sysfs=$(gpu_sysfs_mb mem_info_gtt_total)"; echo "power_w_publisher=$(gpu_power_w)"; echo "vram.sh(amd-smi): $(timeout 60 "$VRAM_SH" 2>&1 | tail -1)"; } > "$D/vram_before.txt"; cat "$D/vram_before.txt"
cut -d' ' -f1 /proc/uptime > "$D/svm_base.txt"
awk '$3=="sda"{print $6}' /proc/diskstats > "$D/sda_base.txt"
grep -E '^(MemAvailable|Cached|MemFree)' /proc/meminfo > "$D/meminfo_at_launch.txt"
echo "$ALIAS" > "$D/alias.txt"
{
 echo "label=$(basename "$D") backend=$BACKEND gpus=$GPUS mtp=$MTP sdma=$SDMA alias=$ALIAS"
 echo "env: ${ENVV[*]:1}"
 echo "binary=$BIN sha256=$(sha256sum "$BIN" | cut -d' ' -f1)"
 echo "git_head=$(git -C "$SRC" rev-parse HEAD) dirty_entries=$(git -C "$SRC" --no-optional-locks status --porcelain 2>/dev/null | wc -l)"
 echo "model=$MODEL model_key=$MKEY"; if [ "$MKEY" = fn ]; then for f in "$(dirname "$MODEL")"/*.gguf; do echo "model_file $(stat -c '%s bytes mtime=%y' "$f") $f"; done; else echo "model_file $(stat -c '%s bytes mtime=%y' "$MODEL") $MODEL"; fi
 echo "model_sha256=not re-hashed"
 [ "$MTP" = on ] && echo "mtp_sidecar=$SIDECAR $(stat -c '%s bytes mtime=%y' "$SIDECAR") expected_sha256=$SIDECAR_SHA256 verified_stamp=$(cat "$SIDECAR.verified" 2>/dev/null || echo none)"
 echo "core_pattern=$(cat /proc/sys/kernel/core_pattern 2>/dev/null) ulimit_c=$(ulimit -c) (core dumps not enabled by this script)"
} > "$D/invariants.txt"
date +%s > "$MARKER"
date +%s.%N > "$D/launch_epoch.txt"
echo "$(ts) launching $(basename "$D")" | tee "$D/start.time"
setsid nohup "${ENVV[@]}" "${CMD[@]}" > "$D/server.log" 2>&1 < /dev/null &
sleep 2
PID=$(pgrep -x llama-server | head -1); [ -n "$PID" ] || { echo "ABORT: server did not start"; exit 13; }
tr '\0' ' ' < /proc/$PID/cmdline | grep -qF -- "$MODEL" || { echo "ABORT: pid $PID cmdline does not match the launched model"; exit 13; }
echo $PID > "$D/server.pid"; tr '\0' ' ' < /proc/$PID/cmdline > "$D/cmdline.txt"; echo >> "$D/cmdline.txt"
tr '\0' '\n' < /proc/$PID/environ 2>/dev/null | grep -E '^(HIP_VISIBLE_DEVICES|GGML_VK_VISIBLE_DEVICES|HSA_ENABLE_SDMA)=' >> "$D/invariants.txt"
setsid nohup "$ON/sampler.sh" "$D/sampler.log" "$D" llama $PID > /dev/null 2>&1 < /dev/null &
echo "pid $PID"; cat "$D/cmdline.txt"
