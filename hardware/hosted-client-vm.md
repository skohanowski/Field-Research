# hosted-client-vm: a CPU-only KVM guest that calls hosted models

A machine profile for entries whose models run on a provider's servers and whose local machine only runs a command line client. No GPU is used here. Entries name it as `hardware: hosted-client-vm`. Each value below carries its capture date and where it was read; "after the fact" means the value was captured after the runs and is assumed, not shown, to match the machine at run time. Anything not listed was not captured. The model host's hardware and engine are unknown for every entry that names this profile.

| item | value | captured | source |
|---|---|---|---|
| GPUs | none listed by `lspci` (no VGA, Display or 3D device) | after the fact 2026-12-20 | entry 0026 environment.md files |
| CPU | AMD Ryzen Threadripper PRO 3945WX (12-core part), 6 vCPUs presented to the guest, 1 socket, 1 thread per core, 1 NUMA node, 96 MiB L3 (6 instances) | after the fact 2026-12-20 | entry 0026 environment.md files |
| RAM | 31.34 GiB presented to the guest (MemTotal 32866752 kB), no swap | after the fact 2026-12-20 | entry 0026 environment.md files |
| Hypervisor | KVM, full virtualisation (`systemd-detect-virt: kvm`). The hypervisor version was not captured | after the fact 2026-12-20 | entry 0026 environment.md files |
| OS and kernel | Ubuntu 24.04.4 LTS, Linux 6.8.0-155-generic, x86_64 | after the fact 2026-12-20 | entry 0026 environment.md files |
| GPU driver and runtime | none used; ROCm unavailable on the guest | after the fact 2026-12-20 | entry 0026 environment.md files |

Build commits are recorded per configuration in each entry's Setup table, not here.
