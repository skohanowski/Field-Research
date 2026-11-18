# Field Research

Field test results and data on what worked and what did not, in various scenarios. The first entries cover hosting AI models on two AMD Radeon Pro V620 GPUs in a virtual machine: which engines start, how fast they run, and what breaks under load.

## How to read it

Start at [FINDINGS.md](FINDINGS.md). For each hardware profile it says what to use, what to avoid and the workaround, and compares every measured configuration in one table. Each clause links to an entry under `entries/`, whose first two or three sentences say what happened and what to do. [INDEX.md](INDEX.md) lists every entry by number, tag and hardware.

Failures, aborted runs and skipped runs are published next to the successes.

## How far to trust it

Everything here comes from a single operator and is unverified unless a reproduction entry links back to it. Within an entry, a figure is more trustworthy when it names a source file in the entry, when the environment was captured at run time, and when a second party reproduced it. Each entry's `Confidence:` line says what applies.

## Hardware

One profile so far: [v620x2-vm](hardware/v620x2-vm.md), two AMD Radeon Pro V620 (gfx1030, 30704 MiB each) and 16 vCPUs of a Threadripper PRO 3945WX with 46.5 GiB of memory in a KVM guest, Ubuntu 24.04.5, Linux 6.8.0-149-generic, amdgpu 7.1.9.31600000. The profile lists each value with its capture date. How throughput and the aider benchmark were measured is in [method/README.md](method/README.md).

## Adding to it

Rules, the entry shape and the commands are in [CONTRIBUTING.md](CONTRIBUTING.md); agents also read [AGENTS.md](AGENTS.md).

## Status

The repository is private for now and will be made public later. It is scrubbed as if public already.

## Licence

Text and data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode). Scripts: MIT. See [LICENSE.md](LICENSE.md) and [LICENSE-MIT](LICENSE-MIT).
