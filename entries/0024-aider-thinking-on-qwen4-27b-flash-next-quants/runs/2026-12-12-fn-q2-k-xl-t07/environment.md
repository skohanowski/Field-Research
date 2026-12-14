# Environment

Captured by the run's own script at run time, 2026-12-12T18:47:20Z (`artifacts/env_capture.txt`); items marked "after the fact" were read on 2026-12-13 (about 18:38 UTC) from the same boot (uptime-derived boot time 2026-12-08 20:41:26). This is not the output of `tools/capture_environment.sh`.

| item | value | when | source |
|---|---|---|---|
| GPUs | 2 x AMD Radeon Pro V620, PCI 01:00.0 and 02:00.0, both used | run time | artifacts/env_capture.txt, artifacts/cmdline.txt |
| GPU memory | 31.98 GiB per card (GPU ECC off); the Vulkan devices list 32752 MiB (31.98 GiB) each | run time (ECC state: boot parameter, see below) | artifacts/env_capture.txt, artifacts/invariants.txt |
| GPU performance level | `auto` on both cards, left as found | run time | artifacts/env_capture.txt |
| Kernel | Linux 6.8.0-151-generic | run time | artifacts/env_capture.txt |
| Kernel command line (amdgpu) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` | after the fact, read 2026-12-13T18:38Z; same boot (booted 2026-12-08 20:41:26, as 0023) | boot parameters read on the host |
| amdgpu module | 7.1.9.31600000, `lockup_timeout` 2000,10000,2000,2000 | after the fact, read 2026-12-13T18:38Z; same boot | module version and parameter read on the host |
| Host memory | 46.5 GiB total (MemTotal 48,736,132 kB); MemAvailable 43,131,916 kB at capture; swap not captured | run time | artifacts/env_capture.txt |
| Docker (aider container) | 29.1.3 (from the captures of the two vLLM arms of the same night; the Flash Next captures have no docker line); the aider container ran with `--memory=12g --memory-swap=12g` | run time | artifacts/stage/command.txt |
| Engine | llama.cpp Vulkan b12191 (6ef57cca0), binary sha256 8f88bf1e...bff9e; full git head and binary hash in the capture | run time | artifacts/env_capture.txt, artifacts/invariants.txt |
| Model files | UD-Q2_K_XL, GGUF shards totalling 74.12 GiB (sum of the shard sizes in the capture) | run time | artifacts/env_capture.txt |
| Vulkan | RADV NAVI21 devices Vulkan0 and Vulkan1 selected (`-dev Vulkan0,Vulkan1`); Mesa version not re-captured | run time (device lines) | artifacts/invariants.txt |
| Hypervisor, CPU model | KVM guest on the profile's host; CPU as in [v620x2-vm](../../../../hardware/v620x2-vm.md), not re-captured | profile | hardware profile |
