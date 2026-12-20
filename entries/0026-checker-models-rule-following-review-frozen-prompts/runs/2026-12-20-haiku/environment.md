# Environment

Not captured at run time. This file was written after the run, on 2026-12-20 (UTC), from the output of `tools/capture_environment.sh` taken at 2026-12-20T01:12:48Z on the client host, and from files the run itself wrote.

- Model host: the provider's hosted service for `claude-haiku-5-5`. Hardware, GPU, kernel, GPU driver and runtime, hypervisor and engine build commit of the model host are unknown. GPUs used locally: none.
- Client host: the [hosted-client-vm](../../../../hardware/hosted-client-vm.md) profile: 6 vCPUs, 31.34 GiB RAM, Ubuntu 24.04.4 LTS, kernel 6.8.0-155-generic, KVM guest (`systemd-detect-virt: kvm`). All of this was read after the fact on 2026-12-20; the kernel at run time was not recorded.
- GPU driver and runtime: none used (hosted models); ROCm unavailable on the client.
- Client tool: the Claude command line, run once per ask with every tool denied and the model id `claude-haiku-5-5` requested. Its version was not captured at run time; `claude --version` read after the fact on 2026-12-20 printed 2.1.289 (Claude Code), assumed to equal the run-time version.
- Model identity: each ask's route record lists the model ids the call's stream named; all 168 list exactly `claude-haiku-5-5`, with one turn, no tool use and no permission denial (artifacts/asks.jsonl has the ask list; the route records are Not published, the raw stream was never kept). Client side only.
- Engine build commit: unknown (hosted model).
