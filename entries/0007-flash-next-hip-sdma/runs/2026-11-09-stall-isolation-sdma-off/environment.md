# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files and in the records of the SDMA-on runs on the same boot. Anything not listed was not recorded.

## Hardware

- AMD Ryzen Threadripper PRO 3945WX (12 cores), 47593 MiB of host memory, as printed by the server of the SDMA-on first attempt on the same boot ([first attempt](../2026-11-09-first-attempt/environment.md)); these servers' own logs were not copied.
- CPU pinning, the host side of the GPU attachment and the number of hardware threads at these starts were not recorded.

## GPUs

Two AMD Radeon Pro V620 cards, architecture gfx1030, as printed by the reproducer of [the reproducer log](../2026-11-09-stall-isolation-sdma-on/artifacts/sdma-repro/A1-repro.log) on the same boot. Power and clocks were not recorded.

## Kernel

Not recorded for these starts. See [the second attempt](../2026-11-09-second-attempt/environment.md) for the same boot.

## Drivers and runtimes

- HIP and ROCm runtime versions are not recorded for these starts.
- Process environment of the servers, read after launch: `HIP_VISIBLE_DEVICES=0,1` and `HSA_ENABLE_SDMA=0` (`artifacts/E2-env_seen.txt`, `artifacts/E2b-env_seen.txt`).

## Hypervisor

Not captured for this run. The 2026-11-10 snapshot in the environment file of entry 0008's `2026-11-10-matrix-hip-sdma-off` run reports a KVM guest; that this run used the same machine rests on the shared boot, not on a capture.

## Build commits

The server log of each start prints build 12191 at abbreviated commit `6ef57cca0` (`artifacts/E2-E2b-server-log-head.txt:4,6`). The command lines carry the same binary path as the SDMA-on second attempt (`artifacts/E2-argv_launched.txt`), whose records give source commit 6ef57cca0890d25e883a918bfc047ce42743434f and binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3. The binary hash of these starts was not recorded; its identity with that binary rests on the shared path, not on a hash.
