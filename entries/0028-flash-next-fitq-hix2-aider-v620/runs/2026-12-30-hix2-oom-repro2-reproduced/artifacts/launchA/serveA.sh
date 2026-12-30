#!/bin/bash
O=<work>/run/hix2-oom
HS=<work>/run/hix2-build/work/hix2/zig-out/hsaco
export HIX2_KV_TRACE=1
exec $O/repro/instr-hip-out/bin/hix2 serve <models>/Qwen3.8-Flash-Next-FITQ-3.21bpw --offline --gpus 0,1 --p2p off --speculator none --no-vision --kv-cache int8 --host localhost --port 8410 --served-model-name flashnext-fitq --hsaco-dir $HS --max-active-seqs 2 --max-seq-len 2048 >> "$1" 2>&1
