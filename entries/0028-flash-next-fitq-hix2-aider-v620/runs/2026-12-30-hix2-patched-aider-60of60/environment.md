# Environment

No environment capture of its own: the window ran with the harness's `--only` selection, which skipped its environment step. The run-time record below was read by the harness at the start and the end of the run (reads only). The nearest full capture is that of the first window, 2026-12-29T22:18:40Z, about 9.5 h earlier, in `../2026-12-29-hix2-fba1ca4-aider-oom/environment.md`: two Radeon Pro V620 (PCI 01:00.0 and 02:00.0), Linux 6.8.0-151-generic, amdgpu 7.1.9.31600000, Mesa 25.2.8 RADV, KVM guest. This run's kernel release and command line, read at its start, equal that capture. Whether the boot is the same was not checked.

## Run-time record

| item | value |
|---|---|
| start (UTC) | 2026-12-30T07:52:46Z |
| stop (UTC) | 2026-12-30T09:48:37Z (6,950.7 s) |
| kernel release | 6.8.0-151-generic |
| kernel command line | `ro console=tty1 console=ttyS0 amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000 crashkernel=512M` (root and boot ids removed) |
| GPU performance level at start and at stop | card0 `auto`, card1 `auto` |
| engine binary | hix2, 104,918,760 bytes, sha256 `8e662aee9c9c979a05a320f0d00c583064537c625185489ccbff1e312a36ec1d`, matches the pin. Built at commit 2d010ca of branch `qwen4-tp-radix-identical` (fba1ca4 plus the `HIX2_KV_TRACE` instrumentation plus the patch) |
| engine source commit recorded by the harness | 2ba155e7ffa4dad6098e0f1d25e2fe3951ef5bb6, the branch head. It differs from 2d010ca only in test code (hunks of `engine.zig` from line 7058 on, the test block starts at 6551); the binary was not rebuilt at 2ba155e. The executable code is that of 2d010ca |
| the patch alone | `../../artifacts/0003-qwen4-tp-keep-radix-state-identical.patch` (`src/model/qwen4/engine.zig` only, no instrumentation), sha256 of the file as published `d538490cc0216bccd0a1afca9531e2a784334985718295bc0b4e4ce4d107fb2f`, of the original `e13b28f065c7d4c212cfe98ca5d2b7d605808d63f73afd26fbe8972be3bebce6` (one trailer line differs, see `../../artifacts/PATCH-NOTE.md`). The patch was pinned and hashed by the harness, not applied by it |
| difference from the first window | the engine binary, and one server environment variable, `HIX2_KV_TRACE=1` (trace on; the first window had none). Every other server and aider argument is the same, with the same GPU code object directory |
| hsaco directory (GPU code objects) | 84 files, 29,953,296 bytes, combined sha256 `669d267d21e2f30c7522b1a76694b43a84d34ed0fa0ac320e8e6f3e99b24a5a9` (the same as the first window's) |
| checkpoint | Qwen3.8-Flash-Next-FITQ.fitq, 98.523 GiB, FITQ header sha256 `456297bea70a0b8328d11a9c11631e710ac7790fec4467fee2470c64a426d31e`, config.json sha256 `889658f2508e8c61d409b02e70e0d78d8d4452ec65aaafbe129805d213d2e74b` (the same as the first window's) |
| server command line | `hix2 serve <model dir> --offline --gpus 0,1 --p2p off --speculator none --no-vision --kv-cache int8 --host localhost --port 8410 --served-model-name flashnext-fitq --hsaco-dir <hsaco dir> --max-active-seqs 4 --max-seq-len 49152` |
| server environment | `env -i` with PATH, HOME, LANG and `HIX2_KV_TRACE=1` (read back from the process: equal) |
| MemAvailable at start | 42.2 GiB |
| kernel events in the interval | 0 |
