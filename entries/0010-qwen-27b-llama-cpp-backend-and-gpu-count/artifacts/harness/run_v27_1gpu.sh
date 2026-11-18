#!/bin/bash
# run_v27_1gpu.sh [--no-mtp] [--dry-run]   Qwen3.8-27B Q4_K_XL, llama.cpp Vulkan build, ONE GPU (the V620 on PCI bus 2 = 02:00.0, the card the HIP baseline used; index resolved at run time), MTP 3.
# Thin wrapper over run_llama.sh. Folder: $RESULTS/v27-1gpu/ (or v27-1gpu-nomtp with --no-mtp, the single fallback attempt run_all.sh makes when the MTP start fails).
D=$(dirname "$(readlink -f "$0")")
LABEL=v27-1gpu; MTP=on; ALIAS=local-qwen-27b-vulkan-1gpu; PASS=()
for a in "$@"; do case $a in
  --no-mtp) LABEL=$LABEL-nomtp; MTP=off; ALIAS=$ALIAS-nomtp;;
  --dry-run) PASS+=(--dry-run);;
  *) echo "usage: run_v27_1gpu.sh [--no-mtp] [--dry-run]"; exit 2;; esac; done
FB=(); [ "$MTP" = on ] && [ "yes" = yes ] && FB=(--fallback-ok)
exec "$D/run_llama.sh" --label "$LABEL" --backend vulkan --gpus 1 --mtp "$MTP" --sdma default --alias "$ALIAS" --cells "single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k" "${FB[@]}" "${PASS[@]}"
