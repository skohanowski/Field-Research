# Environment

Captured by the run's own script at run time, 2026-12-11T04:52:21Z (`artifacts/env_capture.txt`, `artifacts/status.txt`); items marked "after the fact" were read on 2026-12-11 (about 21:03 UTC) from the same boot (booted 2026-12-08 20:41:26; uptime 202255 s at the capture). This is not the output of `tools/capture_environment.sh`.

| item | value | when | source |
|---|---|---|---|
| GPUs | 2 x AMD Radeon Pro V620, PCI 01:00.0 and 02:00.0, both visible to the container | run time | `artifacts/vllm_config.txt`, `artifacts/docker_cmd.txt` |
| GPU memory | 31.98 GiB per card (GPU ECC off); the engine reported 31.49 of 31.98 GiB free at start | run time | `artifacts/server-excerpts.txt` or `artifacts/memory_lines.txt` |
| GPU performance level | `auto` on both cards, left as found | run time | `artifacts/env_capture.txt` |
| Kernel | Linux 6.8.0-151-generic | run time | `artifacts/env_capture.txt` |
| Kernel command line (amdgpu) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` | after the fact, 2026-12-11, same boot | boot parameters read on the host |
| amdgpu module | 7.1.9.31600000, `lockup_timeout` 2000,10000,2000,2000 | after the fact, 2026-12-11, same boot | module version and parameter read on the host |
| Host memory | 46.5 GiB total (MemTotal 48,736,132 kB); MemAvailable 44,436,012 kB at capture; swap not captured in this run | run time | `artifacts/env_capture.txt` |
| Docker | 29.1.3 | run time | `artifacts/env_capture.txt` |
| Container image | digest `sha256:71fbd0e0d14a3d748d163f2f9802dd7b17f575e899d26467216697c242d14c88`, created 2026-12-08T21:24:08Z, 13,508,507,358 bytes; ROCm 7.14 `libamd_smi` preloaded | run time | `artifacts/image_digest.txt`, `artifacts/env_capture.txt`, `artifacts/docker_cmd.txt` |
| Engine | vLLM `0.34.0.post2.dev114+gc534871d9` | run time | server log line 55, `artifacts/server-excerpts.txt` |
| Hypervisor, CPU model | KVM guest on the profile's host; CPU as in [v620x2-vm](../../../../hardware/v620x2-vm.md), not re-captured | profile | hardware profile |
