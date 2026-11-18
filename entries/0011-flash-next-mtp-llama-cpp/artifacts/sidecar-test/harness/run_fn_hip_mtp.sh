#!/bin/bash
# run_fn_hip_mtp.sh [--dry-run]   label fn-hip-mtp: Qwen3.8-Flash-Next IQ3_XXS, llama.cpp hip build, both GPUs layer split 1,1, HIP_VISIBLE_DEVICES=0,1, HSA_ENABLE_SDMA=0, flags exactly as the old overnight-20261118 Flash-Next run of the same backend.
# Speculation: --spec-type draft-mtp --spec-draft-n-max 3 -md <sidecar> (models/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf).
# Cells (same as the old Flash-Next runs): single12k cold/warm, x4 cold/warm, interference_2x40k last. No exact_repeat. No fallback, no retry. Thin wrapper over run_llama.sh --model fn.
# Folder: $SIDECAR_RUN_DIR/fn-hip-mtp/
D=$(dirname "$(readlink -f "$0")")
PASS=()
for a in "$@"; do case $a in
  --dry-run) PASS+=(--dry-run);;
  *) echo "usage: run_fn_hip_mtp.sh [--dry-run]"; exit 2;; esac; done
exec "$D/run_llama.sh" --label fn-hip-mtp --model fn --backend hip --gpus 2 --mtp on --sdma 0 --alias local-flash-next-iq3 --cells "single12k_cold single12k_warm x4_cold x4_warm interference_2x40k" "${PASS[@]}"
