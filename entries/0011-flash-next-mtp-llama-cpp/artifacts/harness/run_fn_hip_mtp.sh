#!/bin/bash
# run_fn_hip_mtp.sh [--dry-run]   label fn-hip-mtp: Qwen3.8-Flash-Next IQ3_XXS, llama.cpp HIP build, both GPUs layer split 1,1, HIP_VISIBLE_DEVICES=0,1, HSA_ENABLE_SDMA=0, flags of the 2026-11-10 HIP SDMA-off matrix run
# (RES/matrix-20261109/sdma0/AXS/cmdline.txt) with ONE change: "--spec-type none" -> "--spec-type draft-mtp --spec-draft-n-max 3". Cells: single12k cold/warm, x4 cold/warm, then interference_2x40k as the LAST cell (no exact_repeat; per-slot ctx 196608/4 = 49152 holds 40000 prompt + 1500 output; est 40 + 8 min cell = 48 min, cap 96).
# Thin wrapper over run_llama.sh --model fn. NO fallback and NO retry: if the server does not start or the log shows MTP rejected/not created the run is 'failed', reason "MTP not supported or rejected".
# Last run of the night (after fn-vulkan-mtp): first to be skipped when time is short. Folder: $RESULTS/fn-hip-mtp/
D=$(dirname "$(readlink -f "$0")")
PASS=()
for a in "$@"; do case $a in
  --dry-run) PASS+=(--dry-run);;
  *) echo "usage: run_fn_hip_mtp.sh [--dry-run]"; exit 2;; esac; done
exec "$D/run_llama.sh" --label fn-hip-mtp --model fn --backend hip --gpus 2 --mtp on --sdma 0 --alias local-flash-next-iq3 --cells "single12k_cold single12k_warm x4_cold x4_warm interference_2x40k" "${PASS[@]}"
