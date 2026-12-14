# Environment

Captured by the run's own script at run time, 2026-12-12T14:30:41Z (`artifacts/env_capture.txt`); items marked "after the fact" were read on 2026-12-13 (about 18:38 UTC) from the same boot (uptime-derived boot time 2026-12-08 20:41:26). This is not the output of `tools/capture_environment.sh`.

| item | value | when | source |
|---|---|---|---|
| GPUs | 2 x AMD Radeon Pro V620, PCI 01:00.0 and 02:00.0, both used | run time | artifacts/env_capture.txt, artifacts/docker_cmd.txt |
| GPU memory | 31.98 GiB per card (GPU ECC off) | run time (ECC state: boot parameter, see below) | artifacts/env_capture.txt |
| GPU performance level | `auto` on both cards, left as found | run time | artifacts/env_capture.txt |
| Kernel | Linux 6.8.0-151-generic | run time | artifacts/env_capture.txt |
| Kernel command line (amdgpu) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` | after the fact, read 2026-12-13T18:38Z; same boot (booted 2026-12-08 20:41:26, as 0023) | boot parameters read on the host |
| amdgpu module | 7.1.9.31600000, `lockup_timeout` 2000,10000,2000,2000 | after the fact, read 2026-12-13T18:38Z; same boot | module version and parameter read on the host |
| Host memory | 46.5 GiB total (MemTotal 48,736,132 kB); MemAvailable 42,663,976 kB at capture; swap not captured | run time | artifacts/env_capture.txt |
| Docker (aider container) | 29.1.3; the aider container ran with `--memory=12g --memory-swap=12g` | run time | artifacts/env_capture.txt, artifacts/stage/command.txt |
| Container image | digest `sha256:2fad6139c2ea9e9e4538adc73fcd673bc9d314326ffff2bf4487503662dd8012`, created 2026-12-07T03:42:09Z, 13,506,199,140 bytes; ROCm 7.14 `libamd_smi` preloaded | run time | artifacts/image_digest.txt, artifacts/env_capture.txt |
| Engine | vLLM 0.34.0.post2.dev112+ge7dce7913 | run time | server log line 9 `version` (`artifacts/server-excerpts.txt`); artifacts/run_notes.md |
| Hypervisor, CPU model | KVM guest on the profile's host; CPU as in [v620x2-vm](../../../../hardware/v620x2-vm.md), not re-captured | profile | hardware profile |
