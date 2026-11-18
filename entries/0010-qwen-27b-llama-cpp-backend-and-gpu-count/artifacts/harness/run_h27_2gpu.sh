#!/bin/bash
# run_h27_2gpu.sh [--no-mtp] [--dry-run]   Qwen3.8-27B Q4_K_XL, llama.cpp HIP build, both GPUs layer split 1,1, MTP 3, HSA_ENABLE_SDMA=0 (owner decision); no interference cell.
# Thin wrapper over run_llama.sh. Folder: $RESULTS/h27-2gpu/ (or h27-2gpu-nomtp with --no-mtp, the single fallback attempt run_all.sh makes when the MTP start fails).
D=$(dirname "$(readlink -f "$0")")
LABEL=h27-2gpu; MTP=on; ALIAS=local-qwen-27b-2gpu; PASS=()
for a in "$@"; do case $a in
  --no-mtp) echo "--no-mtp is only for the Vulkan runs"; exit 2;;
  --dry-run) PASS+=(--dry-run);;
  *) echo "usage: run_h27_2gpu.sh [--no-mtp] [--dry-run]"; exit 2;; esac; done
FB=(); [ "$MTP" = on ] && [ "no" = yes ] && FB=(--fallback-ok)
exec "$D/run_llama.sh" --label "$LABEL" --backend hip --gpus 2 --mtp "$MTP" --sdma 0 --alias "$ALIAS" --cells "single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm" "${FB[@]}" "${PASS[@]}"
