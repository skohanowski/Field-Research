#!/bin/bash
# env_capture.sh RUNDIR BACKEND(hip|vulkan|vllm) [--model 27b|fn] [--dry-run]  -- environment capture taken AT RUN TIME (before the server starts) into $D/env_capture.txt.
# Records, among others, the GPU performance level (left as found; this night does not change it), vram/power per GPU, kernel, binary/image identity, model files,
# whether `sudo -n dmesg` / `sudo -n amd-smi` work, and (vulkan) the vulkaninfo device order with PCI bus. Read-only; sudo only for the two existing read calls above.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); MKEY=27b; while [ $# -gt 0 ]; do case $1 in --dry-run) DRY=1;; --model) MKEY=$2; shift;; *) POS+=("$1");; esac; shift; done
MODEL=$(model_path "$MKEY") || { echo "unknown model key $MKEY"; exit 2; }
D=${POS[0]:?usage: env_capture.sh RUNDIR BACKEND [--dry-run]}; BACKEND=${POS[1]:?}
if [ $DRY = 1 ]; then
  echo "[dry-run] env_capture $BACKEND -> $D/env_capture.txt: date/uptime/kernel/loadavg/meminfo; power_dpm_force_performance_level per card (+PCI); gpu_vram_mb + power; publisher snapshot; sudo -n dmesg ok?; vram.sh ok?"
  echo "[dry-run]   + per backend: hip/vulkan binary sha256, git head, model file size; vulkan: vulkaninfo idx/bus/name map; vllm: docker image digest, image id/created/labels (docker image inspect, "unavailable" on failure), docker --version, model dir listing"
  for c in /sys/class/drm/card?/device/power_dpm_force_performance_level; do echo "[dry-run]   now: $c ($(basename "$(readlink -f "$(dirname "$c")")")) = $(cat "$c")"; done
  exit 0
fi
O=$D/env_capture.txt
{
 echo "captured_utc=$(ts) epoch=$(date +%s) host=$(hostname) label=$(basename "$D") backend=$BACKEND"
 echo "uptime: $(uptime)"; echo "kernel: $(uname -srvm)"; echo "uptime_s=$(cut -d' ' -f1 /proc/uptime)"
 echo "gpu_performance_level (left as found, NOT changed by this night's scripts):"
 for c in /sys/class/drm/card?/device; do echo "  $(basename "$(dirname "$c")") pci=$(basename "$(readlink -f "$c")") power_dpm_force_performance_level=$(cat "$c/power_dpm_force_performance_level" 2>&1) pp_dpm_sclk_active=$(grep '\*' "$c/pp_dpm_sclk" 2>/dev/null | tr -s ' ' | tr '\n' ';')"; done
 echo "gpu_vram_mb_sysfs(pci order)=$(gpu_vram_mb) gpu_power_w_publisher=$(gpu_power_w)"
 echo "publisher: $(curl -s -m 5 localhost:9310/temps | head -c 700)"
 dm=$(sudo -n dmesg 2>/dev/null); echo "sudo_n_dmesg: $([ $? = 0 ] && echo available || echo unavailable)"
 echo "vram.sh(sudo -n amd-smi): $(timeout 60 "$VRAM_SH" 2>&1 | tail -1)"
 echo "meminfo: $(grep -E '^(MemTotal|MemAvailable|Cached)' /proc/meminfo | tr -s ' ' | tr '\n' ' ')"
 echo "core_pattern=$(cat /proc/sys/kernel/core_pattern 2>/dev/null) ulimit_c=$(ulimit -c)"
 case $BACKEND in
  hip|vulkan)
    if [ "$BACKEND" = hip ]; then B=$HIP_BINDIR/llama-server; S=$PW/llama.cpp-quality; else B=$VK_BINDIR/llama-server; S=$PW/llama.cpp-vulkan; fi
    echo "binary=$B sha256=$(sha256sum "$B" | cut -d' ' -f1)"; echo "git_head=$(git -C "$S" rev-parse HEAD) dirty_entries=$(git -C "$S" --no-optional-locks status --porcelain 2>/dev/null | wc -l)"
    echo "cmake_backend: $(grep -E '^GGML_(VULKAN|HIP):' "$S/build/CMakeCache.txt" 2>/dev/null | tr '\n' ' ')"
    echo "model_file[$MKEY]: $(stat -c '%s bytes mtime=%y' "$MODEL") $MODEL"; [ "$MKEY" = fn ] && ls -l "$(dirname "$MODEL")" | awk '{print "  shard", $5, $9}'
    [ "$BACKEND" = vulkan ] && { echo "vulkaninfo map (idx bus name):"; vk_map | sed 's/^/  /'; } ;;
  vllm)
    echo "docker: $(docker --version 2>&1)"; echo "image_digest: $(docker inspect --format '{{index .RepoDigests 0}}' docker.io/blivioniag/vllm-rdna:v0.31.0-extras 2>&1)"
    echo "image_inspect (read-only, before start; failure = unavailable): $( { timeout 20 docker image inspect --format 'id={{.Id}} created={{.Created}} size={{.Size}} repo_tags={{.RepoTags}} repo_digests={{.RepoDigests}} labels={{json .Config.Labels}}' docker.io/blivioniag/vllm-rdna:v0.31.0-extras 2>/dev/null || timeout 20 sudo -n docker image inspect --format 'id={{.Id}} created={{.Created}} size={{.Size}} repo_tags={{.RepoTags}} repo_digests={{.RepoDigests}} labels={{json .Config.Labels}}' docker.io/blivioniag/vllm-rdna:v0.31.0-extras 2>/dev/null; } | head -c 2000 | grep . || echo unavailable)"
    echo "model_dir: $(ls -l "$VLLM_MODEL_DIR" | awk '{print $5, $9}' | tr '\n' ';')" ;;
 esac
} > "$O" 2>&1
echo "wrote $O"
