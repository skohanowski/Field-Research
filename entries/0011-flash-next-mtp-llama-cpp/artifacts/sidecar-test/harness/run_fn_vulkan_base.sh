#!/bin/bash
# run_fn_vulkan_base.sh [--dry-run]   label fn-vulkan-base: Qwen3.8-Flash-Next IQ3_XXS, llama.cpp vulkan build, both GPUs layer split 1,1, flags exactly as the old overnight-20261118 Flash-Next run of the same backend.
# Baseline: NO speculative flags at all (no --spec-type, no -md).
# Cells (same as the old Flash-Next runs): single12k cold/warm, x4 cold/warm, interference_2x40k last. No exact_repeat. No fallback, no retry. Thin wrapper over run_llama.sh --model fn.
# Folder: $SIDECAR_RUN_DIR/fn-vulkan-base/
D=$(dirname "$(readlink -f "$0")")
PASS=()
for a in "$@"; do case $a in
  --dry-run) PASS+=(--dry-run);;
  *) echo "usage: run_fn_vulkan_base.sh [--dry-run]"; exit 2;; esac; done
exec "$D/run_llama.sh" --label fn-vulkan-base --model fn --backend vulkan --gpus 2 --mtp off --sdma default --alias local-flash-next-iq3-vulkan --cells "single12k_cold single12k_warm x4_cold x4_warm interference_2x40k" "${PASS[@]}"
