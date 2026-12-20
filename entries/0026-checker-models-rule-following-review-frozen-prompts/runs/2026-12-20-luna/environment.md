# Environment

Not captured at run time. This file was written after the run, on 2026-12-20 (UTC), from the output of `tools/capture_environment.sh` taken at 2026-12-20T01:12:48Z on the client host, and from files the run itself wrote.

- Model host: the provider's hosted service for `gpt-6-luna`. Hardware, GPU, kernel, GPU driver and runtime, hypervisor and engine build commit of the model host are unknown. GPUs used locally: none.
- Client host: the [hosted-client-vm](../../../../hardware/hosted-client-vm.md) profile: 6 vCPUs, 31.34 GiB RAM, Ubuntu 24.04.4 LTS, kernel 6.8.0-155-generic, KVM guest (`systemd-detect-virt: kvm`). All of this was read after the fact on 2026-12-20; the kernel at run time was not recorded.
- GPU driver and runtime: none used (hosted models); ROCm unavailable on the client.
- Client tool: the Codex command line, version 0.178.0, from the header line of the stderr file of all 252 asks (at run time); started as `codex exec -m gpt-6-luna -s read-only` with a fresh working directory per ask. The same header names reasoning effort `medium` in 252 of 252 asks.
- Model identity: the header line `model: gpt-6-luna` of each ask's stderr file, in 252 of 252 asks. It is the client's own line; the route records no server side model id. Client side only.
- Engine build commit: unknown (hosted model).
