# Environment

Not captured at run time as an environment step. The monitor of the run (`artifacts/monP.log`) and the operator's pre-launch checks give the following; nothing below is a substitute for a capture.

| item | value |
|---|---|
| GPUs | the two Radeon Pro V620 cards of [v620x2-vm](../../../../hardware/v620x2-vm.md), both used |
| kernel, driver | not read in this run; the first window's environment capture (2026-12-29T22:18:40Z) and the second window's start record (2026-12-30T07:52:46Z) bracket it and both read Linux 6.8.0-151-generic with the same kernel command line. The boot was not checked for identity |
| engine binary | hix2 with instrumentation and patch 0003, 104,918,760 bytes, sha256 `8e662aee9c9c979a05a320f0d00c583064537c625185489ccbff1e312a36ec1d` (matched before launch), built at commit 2d010ca of branch `qwen4-tp-radix-identical` |
| server command line | `artifacts/serveA.sh`: `--max-active-seqs 2 --max-seq-len 2048`, otherwise the flags of the first window; `HIX2_KV_TRACE=1` |
| before launch (operator's checks) | production service inactive, no hix2 process, port free, both cards at about 16 MiB VRAM, no amdgpu fault in the previous 24 h of the kernel log, 3,283 s since the previous hix2 start (rule: 930 s) |
| production service | stopped for this work since 2026-12-29T22:18:18Z; no stop or restore was done in this run |
