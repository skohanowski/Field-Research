# Environment

Captured by the run's own script at run time, 2026-12-10T20:01:01Z (`artifacts/env_capture.txt`, `artifacts/status.txt`); items marked "after the fact" were read on 2026-12-11 (about 21:03 UTC) from the same boot (booted 2026-12-08 20:41:26; uptime 170375 s at the capture). This is not the output of `tools/capture_environment.sh`.

| item | value | when | source |
|---|---|---|---|
| GPUs | 2 x AMD Radeon Pro V620, PCI 01:00.0 and 02:00.0, both visible to the container | run time | `artifacts/vllm_config.txt`, `artifacts/docker_cmd.txt` |
| GPU memory | 31.98 GiB per card (GPU ECC off); the engine never reached its memory report; VRAM used was 16 MiB per card before launch | run time | `artifacts/run_notes.md`, `artifacts/memory_lines.txt` |
| GPU performance level | `auto` on both cards, left as found | run time | `artifacts/env_capture.txt` |
| Kernel | Linux 6.8.0-151-generic | run time | `artifacts/env_capture.txt` |
| Kernel command line (amdgpu) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` | after the fact, 2026-12-11, same boot | boot parameters read on the host |
| amdgpu module | 7.1.9.31600000, `lockup_timeout` 2000,10000,2000,2000 | after the fact, 2026-12-11, same boot | module version and parameter read on the host |
| Host memory | 46.5 GiB total (MemTotal 48,736,132 kB); MemAvailable 42,843,588 kB at capture; swap not captured in this run | run time | `artifacts/env_capture.txt` |
| Docker | 29.1.3 | run time | `artifacts/env_capture.txt` |
| Container image | digest `sha256:2fad6139c2ea9e9e4538adc73fcd673bc9d314326ffff2bf4487503662dd8012`, created 2026-12-07T03:42:09Z, 13,506,199,140 bytes; ROCm 7.14 `libamd_smi` preloaded | run time | `artifacts/image_digest.txt`, `artifacts/env_capture.txt`, `artifacts/docker_cmd.txt` |
| Engine | vLLM `0.34.0.post2.dev112+ge7dce7913` | run time | server log line 51, `artifacts/server.log` |
| Hypervisor, CPU model | KVM guest on the profile's host; CPU as in [v620x2-vm](../../../../hardware/v620x2-vm.md), not re-captured | profile | hardware profile |
