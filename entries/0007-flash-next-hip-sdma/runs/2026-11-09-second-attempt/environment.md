# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files. Anything not listed was not recorded.

## Hardware

- The same guest as the first attempt: an AMD Ryzen Threadripper PRO 3945WX (12 cores), 16 hardware threads, 47593 MiB of host memory, as printed by the first attempt's server on the same guest (`../2026-11-09-first-attempt/artifacts/server.log:8-9`); this run's server log is excerpted, not copied.
- Memory at launch: available 45277324 kB, page cache 40656976 kB, free 3902240 kB (`artifacts/launch-records.txt`).
- Uptime was 11 h 53 min at 08:14:34Z, so the boot was near 20:21 on 2026-11-08, the same boot as the first attempt (`artifacts/stall-evidence.txt`, top block).
- CPU model of the host, pinning, passthrough configuration and host memory were not recorded.

## GPUs

- Two AMD Radeon Pro V620, 30704 MiB each, architecture gfx1030 (`../2026-11-09-stall-isolation-sdma-on/artifacts/sdma-repro/A1-repro.log:4-5`, printed by the reproducer on the same machine; the first attempt's server log prints the devices as ROCm0 and ROCm1 at 30704 MiB, `../2026-11-09-first-attempt/artifacts/server.log:6-7`).
- Power during the final stall: 6 to 17 W at 0 percent busy on both cards (`artifacts/aider-watch.log`, last lines).

## Kernel

- The kernel log's first line is truncated at `Linux version 6.8.0-149-g`, consistent with a 6.8.0-149 generic kernel. The kernel log had 1368 lines at the end; no line stamped after the launch and no SVM failure were recorded (`artifacts/kernel-log-excerpt.txt`).

## Drivers and runtimes

- amdgpu DRM driver 3.65.0 (`../2026-11-09-first-attempt/artifacts/kernel-log-excerpt.txt`, same boot). The driver package version is not recorded.
- HIP and ROCm runtime versions are not recorded. A snapshot of the guest taken on 2026-11-10 (the environment file of [entry 0008, `2026-11-10-matrix-hip-sdma-off`](../../../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/environment.md)) lists ROCm 10.1.0; it postdates this run by one day and is not taken as this run's state.
- Environment of the server: `HIP_VISIBLE_DEVICES=0,1` (`artifacts/invariants.txt:11`). The launcher filtered the captured environment to that variable; `HSA_ENABLE_SDMA` is not recorded for this run.
- Benchmark harness: aider commit `5dc9490`, edit format whole (`artifacts/aider-per-exercise.tsv:2`); the benchmark container image is not recorded.

## Hypervisor

Not captured for this run. The 2026-11-10 snapshot in the environment file of entry 0008's `2026-11-10-matrix-hip-sdma-off` run reports a KVM guest; that this run used the same guest rests on the shared machine and boot, not on a capture.

## Build commits

```
llama.cpp HIP build: source commit 6ef57cca0890d25e883a918bfc047ce42743434f (clean working tree at launch, dirty_entries=0), server build string b12191-6ef57cca0.
Binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3.
Model: Qwen3.8-Flash-Next UD-IQ3_XXS, four shards of 10946618, 49946027488, 4869325888 and 28800138432 bytes; not hashed.
```

Source: `artifacts/invariants.txt`.
