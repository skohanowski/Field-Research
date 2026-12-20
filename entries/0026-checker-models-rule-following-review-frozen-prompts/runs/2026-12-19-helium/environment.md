# Environment

Not captured at run time. This file was written after the run, on 2026-12-20 (UTC), from the output of `tools/capture_environment.sh` taken at 2026-12-20T01:12:48Z on the client host, and from files the run itself wrote.

- Model host: the provider's hosted service for `gemini-helium-medium`. Hardware, GPU, kernel, GPU driver and runtime, hypervisor and engine build commit of the model host are unknown. GPUs used locally: none.
- Client host: the [hosted-client-vm](../../../../hardware/hosted-client-vm.md) profile: 6 vCPUs, 31.34 GiB RAM, Ubuntu 24.04.4 LTS, kernel 6.8.0-155-generic, KVM guest (`systemd-detect-virt: kvm`). All of this was read after the fact on 2026-12-20; the kernel at run time was not recorded.
- GPU driver and runtime: none used (hosted models); ROCm unavailable on the client.
- Client tool: the Antigravity command line (`agy`) in plan mode with its sandbox flag and `--model gemini-helium-medium`, one fresh empty directory per ask. The command line's own version was not captured; each ask's log names language server version 1.6.1 (192 of 192 logs).
- Model identity: each ask's agy log holds one start line naming `gemini-helium-medium` and override labels `Gemini Helium (Medium)` and no other label, in 192 of 192 asks. Client side only.
- Engine build commit: unknown (hosted model).
