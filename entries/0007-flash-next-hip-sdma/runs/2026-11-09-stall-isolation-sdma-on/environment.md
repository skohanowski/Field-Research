# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files and in the second attempt's records. Anything not listed was not recorded.

## Hardware

- AMD Ryzen Threadripper PRO 3945WX (12 cores), 47593 MiB of host memory, as printed by the server of the first attempt on the same boot (`../2026-11-09-first-attempt/artifacts/server.log:8-9`); the stall-isolation servers' own logs are excerpted, not copied.
- CPU pinning, the host side of the GPU attachment and the number of hardware threads at these starts were not recorded.

## GPUs

- Two AMD Radeon Pro V620 cards, architecture gfx1030, printed by the reproducer (`artifacts/sdma-repro/A1-repro.log:4-5`).
- Power during the hangs: 6 to 7 W at 0 percent busy (`artifacts/E1-samples.log`).

## Kernel

Not recorded for these starts. The second attempt's kernel log on the same boot is described in [the second attempt](../2026-11-09-second-attempt/environment.md).

## Drivers and runtimes

- HIP and ROCm runtime versions are not recorded. The reproducer was built with `hipcc` for gfx1030 (`artifacts/sdma-repro/build.sh`); the compiler version is not recorded.
- Process environment of the servers, read after launch: `HIP_VISIBLE_DEVICES=0,1` only, so `HSA_ENABLE_SDMA` was unset (`artifacts/E1-env_seen.txt`, `artifacts/E1b-env_seen.txt`).

## Hypervisor

Not captured for this run. The 2026-11-10 snapshot in the environment file of entry 0008's `2026-11-10-matrix-hip-sdma-off` run reports a KVM guest; that this run used the same machine rests on the shared boot, not on a capture.

## Build commits

The server log of each start prints build 12191 at abbreviated commit `6ef57cca0` (`artifacts/E1-E1b-server-log-head.txt:4,6`). The command lines carry the same binary path as the second attempt (`artifacts/E1-argv_launched.txt`), whose records give source commit 6ef57cca0890d25e883a918bfc047ce42743434f and binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3 ([the second attempt](../2026-11-09-second-attempt/environment.md)). The binary hash of these starts was not recorded; its identity with that binary rests on the shared path, not on a hash.
