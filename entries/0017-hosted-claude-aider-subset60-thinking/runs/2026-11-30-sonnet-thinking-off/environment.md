# Environment

Not captured at run time. Read after the fact on 2026-11-30, the day of the run:

- Model host: the hosted Anthropic API; hardware, engine and build are unknown. GPUs used: none locally.
- Client host: the [v620x2-vm](../../../../hardware/v620x2-vm.md) guest that ran entry 0016 (same working tree and the same image tag), kernel 6.8.0-151-generic (`uname -r`, read after the fact). Its GPUs were not used.
- Client: the aider benchmark container, image tag `aider-benchmark`, image ID `sha256:6ea21b56b521...` created 2026-11-09 (read after the fact with `docker image inspect`; entry 0016 recorded the tag only, so whether it used the same image ID is not shown). Aider `0.86.3.dev`, harness commit `5dc9490` (both from `artifacts/stats.txt`). litellm 1.82.3 is the pin in the aider source tree at that commit; the version installed in the image was not captured ([../../artifacts/aider-source-excerpts.txt](../../artifacts/aider-source-excerpts.txt)).
- GPU driver and runtime: none used by these runs (hosted API; the client only ran the aider container, so the guest's amdgpu and HIP/ROCm stack was not exercised and was not captured for this entry).
- Hypervisor: KVM, full virtualisation (`systemd-detect-virt: kvm`), as recorded for the client guest in [hardware/v620x2-vm.md](../../../../hardware/v620x2-vm.md) (Hypervisor row, line 12); the hypervisor version was not captured (version not recorded).
- Container limits: 12 GiB memory, host network (`artifacts/command.txt`).
