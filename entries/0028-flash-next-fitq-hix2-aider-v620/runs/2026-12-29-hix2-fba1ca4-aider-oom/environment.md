# Environment

Captured by the harness's own environment step (`tools/capture_environment.sh` output, label `window`) at 2026-12-29T22:18:40Z, between sessions with no server and no test holding the cards, on the boot that carried the run. The run-time record at the top was read by the harness at the start of the session (22:18:55Z). The stop of the run was not recorded because the runner was ended by SIGKILL.

## Run-time record

| item | value |
|---|---|
| start (UTC) | 2026-12-29T22:18:55Z |
| stop (UTC) | not recorded |
| kernel release | 6.8.0-151-generic |
| kernel command line | `ro console=tty1 console=ttyS0 amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000 crashkernel=512M` (root and boot ids removed) |
| GPU performance level at start | card0 `auto`, card1 `auto` |
| GPU performance level at stop | unknown |
| engine binary | hix2, 111,922,688 bytes, sha256 `491b24f1522bd21523af23844a09b299d63e1cd8aa7ed802cdd3a89f6a5999b7`, matches the pin |
| engine source commit | fba1ca4ac8950d1295f6fcbcbd8c36448a9827ac |
| hsaco directory (GPU code objects) | 84 files, 29,953,296 bytes, combined sha256 `669d267d21e2f30c7522b1a76694b43a84d34ed0fa0ac320e8e6f3e99b24a5a9` |
| checkpoint | Qwen3.8-Flash-Next-FITQ.fitq, 98.523 GiB, FITQ header sha256 `456297bea70a0b8328d11a9c11631e710ac7790fec4467fee2470c64a426d31e`, config.json sha256 `889658f2508e8c61d409b02e70e0d78d8d4452ec65aaafbe129805d213d2e74b` |
| server command line | `hix2 serve <model dir> --offline --gpus 0,1 --p2p off --speculator none --no-vision --kv-cache int8 --host localhost --port 8410 --served-model-name flashnext-fitq --hsaco-dir <hsaco dir> --max-active-seqs 4 --max-seq-len 49152` |
| server environment | `env -i` with PATH, HOME and LANG only; no `HIX2_KV_TRACE` |
| MemAvailable at start | 41.2 GiB |
| kernel events in the interval | unknown (no stop record) |

## Output of tools/capture_environment.sh (2026-12-29T22:18:40Z)

Hardware: AMD Ryzen Threadripper PRO 3945WX (12-core part), 16 vCPUs presented to the guest, 1 socket, 1 NUMA node, MemTotal 46.5 GiB, no swap. GPUs: two AMD Radeon Pro V620 (Navi 21, gfx1030) at PCI 01:00.0 and 02:00.0, GPU ECC off. Kernel Linux 6.8.0-151-generic, Ubuntu 24.04.5 LTS. amdgpu module 7.1.9.31600000. ROCm userspace: unavailable (the hix2 banner names backend kfd_aql). Vulkan instance 1.3.275, Mesa 25.2.8 RADV, libdrm-amdgpu1 2.4.125. Hypervisor: KVM, full virtualisation. Build commits recorded by the capture: hix2 fba1ca4ac8950d1295f6fcbcbd8c36448a9827ac, llama.cpp 6ef57cca0890d25e883a918bfc047ce42743434f (the production service's build, not used in this run). Python 3.12.3.

The machine is the one in [v620x2-vm](../../../../hardware/v620x2-vm.md). Its PCI addresses, GPU model and kernel release equal those in the environment note of the reference run of entry 0024 (`../../../0024-aider-thinking-on-qwen4-27b-flash-next-quants/runs/2026-12-12-fn-iq3-xxs-t10/environment.md`). That note recorded only the amdgpu parameters of the kernel command line (read after the fact, 2026-12-13T18:38Z) and no Mesa version, so the full command line and the Mesa version are not shown equal. Whether both runs were on the same boot was not checked; the reference boot was 2026-12-08 20:41:26.

## Model files (sizes read with stat; shard hashes were not recomputed)

Qwen3.8-Flash-Next-FITQ.fitq 98.523 GiB; tokenizer.json 0.012 GiB; vocab.json 0.006 GiB; merges.txt 0.003 GiB; fitq_stats.json 0.008 GiB; the other files (config, templates, README, licence, manifest) are under 0.001 GiB each.
