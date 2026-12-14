# Environment (first attempt, both arms; each arm has its own `env_capture.txt` under its artifacts folder)

Captured by the run's own script at run time, 2026-12-11T20:43:24Z (`artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt`); items marked "after the fact" were read on 2026-12-13 (about 18:38 UTC) from the same boot (uptime-derived boot time 2026-12-08 20:41:26). This is not the output of `tools/capture_environment.sh`.

| item | value | when | source |
|---|---|---|---|
| GPUs | 2 x AMD Radeon Pro V620, PCI 01:00.0 and 02:00.0, both used | run time | artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt, artifacts/vllm-qwen4-hi2v6-tp2/docker_cmd.txt |
| GPU memory | 31.98 GiB per card (GPU ECC off) | run time (ECC state: boot parameter, see below) | artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt |
| GPU performance level | `auto` on both cards, left as found | run time | artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt |
| Kernel | Linux 6.8.0-151-generic | run time | artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt |
| Kernel command line (amdgpu) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` | after the fact, read 2026-12-13T18:38Z; same boot (booted 2026-12-08 20:41:26, as 0023) | boot parameters read on the host |
| amdgpu module | 7.1.9.31600000, `lockup_timeout` 2000,10000,2000,2000 | after the fact, read 2026-12-13T18:38Z; same boot | module version and parameter read on the host |
| Host memory | 46.5 GiB total (MemTotal 48,736,132 kB); MemAvailable 42,674,780 kB at capture; swap not captured | run time | artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt |
| Docker (aider container) | 29.1.3; the aider container ran with `--memory=12g --memory-swap=12g` | run time | artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt, artifacts/vllm-qwen4-hi2v6-tp2/stage/command.txt |
| Container image | digest `sha256:71fbd0e0d14a3d748d163f2f9802dd7b17f575e899d26467216697c242d14c88`, created 2026-12-08T21:24:08Z, 13,508,507,358 bytes; ROCm 7.14 `libamd_smi` preloaded | run time | artifacts/vllm-qwen4-hi2v6-tp2/image_digest.txt, artifacts/vllm-qwen4-hi2v6-tp2/env_capture.txt |
| Engine | vLLM 0.34.0.post2.dev114+gc534871d9 | run time | server log line 9 `version` (`artifacts/vllm-qwen4-hi2v6-tp2/server-excerpts.txt`); artifacts/vllm-qwen4-hi2v6-tp2/run_notes.md |
| Hypervisor, CPU model | KVM guest on the profile's host; CPU as in [v620x2-vm](../../../../hardware/v620x2-vm.md), not re-captured | profile | hardware profile |
