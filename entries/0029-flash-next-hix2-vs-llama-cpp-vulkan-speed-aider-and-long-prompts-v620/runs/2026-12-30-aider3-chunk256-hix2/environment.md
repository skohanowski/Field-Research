# Environment

`tools/capture_environment.sh` was not run for this label or its output is missing: the planned environment steps `S1.env` and `SESSA.env` are listed as not-reached in `artifacts/steps.tsv` (no reason recorded). The amdgpu version, GPU memory and ECC state were not captured for this run. Nothing below is a substitute for it; the run-time record is the only environment data of this run.

## Run-time record (read by the harness at the start and end of the run; reads only, no GPU opened)

| item | value |
|---|---|
| start (UTC) | 2026-12-30T19:30:18Z |
| stop (UTC) | 2026-12-30T20:49:55Z |
| kernel release | 6.8.0-151-generic |
| kernel command line (root and boot ids removed) | ro console=tty1 console=ttyS0 amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000 crashkernel=512M |
| GPU performance level at start (power_dpm_force_performance_level) | card0 auto, card1 auto |
| GPU performance level at stop | card0 auto, card1 auto |
| engine binary | hix2, 112018720 bytes, sha256 6a144517f5f1749632ba2f867aaa59f0202ae3097c6d263df65eb31f88572fed, matches the pin |
| engine source commit | fba1ca4ac8950d1295f6fcbcbd8c36448a9827ac, matches the pin |
| engine binary and environment: difference from earlier windows | Differences from the scored run of 0028 (window 2: 48 of 60 within two tries, 28 first try, 6817 s): (1) engine binary sha256 6a144517f5f1749632ba2f867aaa59f0202ae3097c6d263df65eb31f88572fed, the clean speed build of upstream fba1ca4 plus patch 0003 only, without the HIX2_KV_TRACE instrumentation (window 2: sha256 8e662aee9c9c979a05a320f0d00c583064537c625185489ccbff1e312a36ec1d, built at 2d010ca, fba1ca4 plus the trace instrumentation plus the same patch), with its own hsaco directory (all 84 files differ by sha256 from window 2's); patch 0003 sha256 e13b28f065c7d4c212cfe98ca5d2b7d605808d63f73afd26fbe8972be3bebce6 (src/model/qwen4/engine.zig only); (2) server environment HIX2_QWEN4_MIXED_PREFILL_CHUNK=256 and no HIX2_KV_TRACE (window 2: HIX2_KV_TRACE=1 and no chunk variable); the aider run's full server log has 0 [hix2-kvtrace] lines; 256 is the value of arm T of the speed run. Every other server and aider argument, the checkpoint (FITQ 3.21 bpw), the image, the exercises, threads, thinking, temperature 1.0, limits and timeouts are the same as in window 2 |
| hsaco directory | 84 files, 29953288 bytes, combined sha256 e6cdfc269d5e21ef0f61578894623264f4b14b9d746ff87ba9c769862474dfe2 |
| checkpoint | Qwen3.8-Flash-Next-FITQ.fitq, 98.523 GiB, FITQ header (preamble plus JSON) sha256 456297bea70a0b8328d11a9c11631e710ac7790fec4467fee2470c64a426d31e |
| checkpoint config.json sha256 | 889658f2508e8c61d409b02e70e0d78d8d4452ec65aaafbe129805d213d2e74b |
| server command line | <path>/hix2-speed/build/out/bin/hix2 serve <path> --offline --gpus 0,1 --p2p off --speculator none --no-vision --kv-cache int8 --host localhost --port 8410 --served-model-name flashnext-fitq --hsaco-dir <path>/hix2-speed/build/out/hsaco --max-active-seqs 4 --max-seq-len 49152 |
| server environment variables | env -i PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin HOME=<path>/state/hix-home LANG=C.UTF-8 HIX2_QWEN4_MIXED_PREFILL_CHUNK=256  |
| MemAvailable at start | 41.1 GiB |
| kernel events in the interval (lib/kev.py rules) | 0 |

### Model files (sizes read with stat; the recorded shard hashes were not recomputed)

| file | GiB |
|---|---|
| DOWNLOAD_MANIFEST.txt | 0.0 |
| LICENSE | 0.0 |
| Qwen3.8-Flash-Next-FITQ.fitq | 98.523 |
| README.md | 0.0 |
| chat_template.jinja | 0.0 |
| config.json | 0.0 |
| fitq_stats.json | 0.008 |
| generation_config.json | 0.0 |
| merges.txt | 0.003 |
| preprocessor_config.json | 0.0 |
| tokenizer.json | 0.012 |
| tokenizer_config.json | 0.0 |
| video_preprocessor_config.json | 0.0 |
| vocab.json | 0.006 |
