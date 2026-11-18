# Environment

No environment capture (`tools/capture_environment.sh`) was made for this run. The items below are the fragments recorded in the run's own files. Anything not listed was not recorded. The second attempt and the stall experiments ran on the same guest within the same boot (uptime lines in `artifacts/stall-evidence.txt` and `../2026-11-09-second-attempt/artifacts/stall-evidence.txt`).

## Hardware

- The server log reports an AMD Ryzen Threadripper PRO 3945WX (12 cores), 47593 MiB of host memory, 16 hardware threads with 8 used for generation and batch processing (`artifacts/server.log:8-9`; devices at `:6-7` and `:111-112`).
- Memory at launch: available 45274932 kB, page cache 39914968 kB, free 4541380 kB (`artifacts/launch-records.txt`).
- Uptime at 05:11:56Z was 8 h 50 min, so the guest booted near 20:21 on 2026-11-08 and had not rebooted since (`artifacts/stall-evidence.txt`, threads.txt block).
- CPU model of the host, pinning, passthrough configuration and host memory were not recorded.

## GPUs

- Two AMD Radeon Pro V620, 30704 MiB each (`artifacts/server.log`, device lines; sizes as in the single-slot run). Architecture gfx1030 is not in this run's files; the reproducer log on the same guest prints `arch=gfx1030` (`../2026-11-09-stall-isolation-sdma-on/artifacts/sdma-repro/A1-repro.log:4-5`).
- Memory use during the stall: 29464 and 29896 MB on the two cards; power 8 and 18 W (`artifacts/stall-evidence.txt`, sampler block).

## Kernel

- The kernel log's first line is truncated at `Linux version 6.8.0-149-g` (`artifacts/kernel-log-excerpt.txt`), consistent with a 6.8.0-149 generic kernel. The kernel log had 1368 lines at the end of the run; no line stamped after the launch and no SVM failure were recorded (`artifacts/kernel-log-excerpt.txt`).

## Drivers and runtimes

- amdgpu DRM driver 3.65.0; HMM registered 30704 MB device memory; runtime power management not available on the second card (`artifacts/kernel-log-excerpt.txt`). The driver package version is not recorded.
- HIP and ROCm runtime versions are not recorded. A snapshot of the guest taken on 2026-11-10 (the environment file of [entry 0008, `2026-11-10-matrix-hip-sdma-off`](../../../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/environment.md)) lists ROCm 10.1.0; it postdates this run by one day and is not taken as this run's state.
- Environment of the server: `HIP_VISIBLE_DEVICES=0,1`, recorded from the process environment (`artifacts/invariants.txt:11`). The launcher filtered the captured environment to that variable, so the presence or absence of `HSA_ENABLE_SDMA` in the process was not recorded.
- `/props` at health: 4 slots of 49152 tokens, alias `local-flash-next-iq3`, temperature 0, build string `b12191-6ef57cca0` (`artifacts/invariants.txt:12-13`).
- Benchmark harness: aider commit `5dc9490`, as recorded in the second attempt's per-exercise result files (`../2026-11-09-second-attempt/artifacts/aider-per-exercise.tsv:2`); the benchmark container image is not recorded.

## Hypervisor

Not captured for this run. The 2026-11-10 snapshot in the environment file of entry 0008's `2026-11-10-matrix-hip-sdma-off` run reports a KVM guest; that this run used the same guest rests on the shared machine and boot, not on a capture.

## Build commits

```
llama.cpp HIP build: source commit 6ef57cca0890d25e883a918bfc047ce42743434f (clean working tree at launch, dirty_entries=0), server build string b12191-6ef57cca0.
Binary sha256 9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3.
Model: Qwen3.8-Flash-Next UD-IQ3_XXS, four shards of 10946618, 49946027488, 4869325888 and 28800138432 bytes; not hashed.
```

Source: `artifacts/invariants.txt`.
