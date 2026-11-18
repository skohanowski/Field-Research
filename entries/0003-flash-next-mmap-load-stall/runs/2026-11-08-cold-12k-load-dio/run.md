---
status: unverified
---

# Cold 12k run: Flash-Next IQ3_XXS, full offload, --load-mode dio

Run status is `unverified`: one cell was measured and not independently checked; the five other cells of the method were not run.

## Purpose

Launch the full-offload configuration of Flash-Next IQ3_XXS (no `--n-cpu-moe`) with `--load-mode dio` and measure whether it becomes healthy, how much it reads from disk, and a single-stream 12k-token cold prompt. Under the default load mode, full offload of this model did not become healthy within 1200 s ([entry 0003](../../README.md)). The run is the second of two launches of one series; the first, with `--load-mode none`, is [2026-11-08-cold-12k-load-none](../2026-11-08-cold-12k-load-none/run.md).

## Differences from procedure

- One slot of 32768 tokens instead of the 4 slots of 49152 of the method; loopback binding; alias `local-flash-next` (`artifacts/cmdline.txt`).
- Only `single12k_cold` ran (seeds 0, 1, 2). The other cells of the method were not run.
- The page cache was warm at launch: 43919460 kB cached (`artifacts/meminfo_at_launch.txt:3`).
- The launcher in `artifacts/` is a parameterised copy, not the as-run script. The as-run command line is `artifacts/cmdline.txt`, recorded from the process arguments at launch.
- The benchmark client, thermal publisher, guard and monitor scripts are not in the folder.

## Outcome

No failure or abort: the server stayed up, all three client calls returned 0, and the kernel-log filter recorded no line since launch. The cells not run are listed first because they limit the run: four-stream, warm single-stream, aider and OpenCode cells were not run.

- **Launch to stop (UTC, 2026-11-08):** launched 20:43:38, healthy at 35.4 s (20:44:13), server gone 20:46:32 (`artifacts/start.time`, `artifacts/healthy.time`, `artifacts/stopped.time`). The in-log timestamps put the end of tensor loading at 30.2 s and `listening` at 30.7 s after process start (`artifacts/server.log:196,280`).
- **Load:** 54831845376 bytes read from the system disk when healthy (`artifacts/meminfo_post.txt:9`); 49/49 layers offloaded; the embedding table in `CPU_Mapped` (`artifacts/server.log:191-195`).
- **Cell `single12k_cold`:** first token 9.27 s, decode 21.3 t/s, prefill 1306.5 t/s, medians of seeds 0 to 2, which started at 20:44:22, 20:45:05 and 20:45:51 (`results.jsonl:1`, `artifacts/client-rows.jsonl`, `artifacts/bench_rc.txt`). Server-side timing for the seed-0 request: prompt 12068 tokens in 9314.11 ms (1295.67 t/s), 539 tokens in 25251.53 ms (`artifacts/server.log:342-343`).
- **Kernel log:** no SVM failure line (`artifacts/svm_ts.txt`, empty) and no other line since launch (`artifacts/dmesg_other_since_launch.txt`, empty).
- **Thermal:** the guard margin was 68.0 C before launch, 66.0, 62.0 and 60.0 C before the seeds and 58.0 C after the kill (`artifacts/guard_*.txt`). The GPU monitor read UNTHROTTLED in all 22 per-GPU readings of `artifacts/thermal.log`; the highest hwmon junction temperature was 43 C and the highest socket power 64 W.
- **After stop:** both cards back to 16 MB used and 9 W (`artifacts/after_kill.txt`).

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 20:43:38 | Guard passes (margin 68.0 C); server launched | `artifacts/guard_before.txt`, `artifacts/start.time` |
| 20:44:13 | `/health` returns 200 (35.4 s) | `artifacts/health_poll.log:4` |
| 20:44:22 | Warm-up request (16 tokens) and `single12k_cold` seed 0 start | `artifacts/warmup.json`, `results.jsonl:1` |
| 20:45:05 | Seed 1 starts | `artifacts/run_telemetry.log` |
| 20:45:51 | Seed 2 starts | `artifacts/run_telemetry.log` |
| 20:46:32 | Server gone | `artifacts/stopped.time` |

## Sources

All files are in this run folder. Figures: `results.jsonl`; `artifacts/client-rows.jsonl` and `artifacts/bench_seed*.out` (client); `artifacts/server.log` (server); `artifacts/meminfo_*.txt`, `artifacts/run_telemetry.log`, `artifacts/monitor_c3.log` (memory and disk); `artifacts/thermal.log`, `artifacts/guard_*.txt` (thermal). Cell end times are not recorded separately from the telemetry files.
