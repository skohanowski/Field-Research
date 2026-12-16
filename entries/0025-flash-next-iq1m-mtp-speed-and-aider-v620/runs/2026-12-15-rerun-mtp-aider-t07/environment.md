# Environment

Captured by the run's own script at run time, 2026-12-15T17:27:40Z (`artifacts/env_capture.txt`; uptime line "17:27:40 up 6 days, 20:46,  5 users,  load average: 0.35, 0.40, 0.36"). Items marked "profile" or "after the fact" were not captured by this run. This is not the output of `tools/capture_environment.sh`.

| item | value | when | source |
|---|---|---|---|
| GPUs | 2 x AMD Radeon Pro V620 (Vulkan0 and Vulkan1, RADV NAVI21), both used, layer split 1:1; the device list shows 32752 MiB (31.98 GiB) each | run time | artifacts/invariants.txt, artifacts/cmdline.txt |
| GPU ECC | not captured at run time; 31.98 GiB per card is the ECC-off figure of the [hardware profile](../../../../hardware/v620x2-vm.md) | profile | hardware profile |
| GPU performance level | `auto` on both cards, left as found | run time | artifacts/env_capture.txt |
| Kernel | Linux 6.8.0-151-generic | run time | artifacts/env_capture.txt |
| Boot | the uptime line puts the boot at about 2026-12-08T20:42Z, the boot that [0024](../../../0024-aider-thinking-on-qwen4-27b-flash-next-quants/runs/2026-12-12-fn-iq3-xxs-t10/environment.md) records as 2026-12-08 20:41:26 | derived from the uptime line | artifacts/env_capture.txt |
| Kernel command line (amdgpu), amdgpu module | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000`; module 7.1.9.31600000; both as read on 2026-12-13 for the same boot | after the fact (0024) | 0024 environment.md |
| Vulkan | RADV; Mesa version not captured at run time (profile: 25.2.8, read 2026-11-10) | profile | hardware profile |
| Hypervisor, CPU, RAM | KVM guest; CPU AMD Ryzen Threadripper PRO 3945WX as named in the server log; MemTotal 48736132 kB at capture | profile; run time (CPU name, MemTotal) | hardware profile; artifacts/server-excerpts.txt, artifacts/env_capture.txt |
| Engine | llama.cpp Vulkan build 13171 (d967bd480), Unsloth build; binary sha256 ea2916a647365c3a358197f6dea3baa12723d467fbf2bd01b8953996dcd22687; the capture reports `not a git repository`, so the commit is the build line of the server log | run time | artifacts/env_capture.txt, artifacts/server-excerpts.txt |
| Model files | UD-IQ1_M, 3 shards of 10946618, 39196009888 and 28800138432 bytes (63.33 GiB per the server log); shard sha256 values copied from an earlier download check, not re-hashed at run time | run time (sizes); earlier check (hashes) | artifacts/invariants.txt, artifacts/server-excerpts.txt, [VERIFY.md](../../artifacts/harness/VERIFY.md) |
| Draft head | `mtp-Qwen3.8-Flash-Next-shared-Q8_0.gguf`, Q8_0, 2.58 GiB (8.52 BPW), 2.61 B parameters per the server log; sha256 not recorded | run time | artifacts/server-excerpts.txt, artifacts/cmdline.txt |
| Aider | commit 5dc9490, whole-file format, run in the `aider-benchmark` container (12 GB memory limit; image id not recorded) | run time | artifacts/stage/command.txt, artifacts/aider-results.jsonl |
