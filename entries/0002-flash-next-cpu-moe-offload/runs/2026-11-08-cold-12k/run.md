---
status: unverified
---

# Flash-Next IQ3_XXS on HIP with 4 CPU MoE layers: cold 12k run

Run status is `unverified`: two cells were measured plus one diagnostic row, none independently checked, and five cells were not run. One server instance, started 2026-11-08 05:04:00Z (UTC), stopped 05:21:33Z. Build `f7591a6a01f9273de03331732bdc0b39721168be` (server build 12190).

## Purpose

Measure the load behaviour and the single-stream cold cell of the method ([method/README.md](../../../../method/README.md)) for the configuration with `--n-cpu-moe 4`, the default mmap load and a lazily read embedding table, on two Radeon Pro V620 GPUs.

## Outcome

- **The server became healthy 802.5 s after launch** (05:17:23Z), with the default memory-mapped load, the embedding table read lazily, and four layers' MoE tensors held on the CPU. The 4758 kernel `SVM mapping failed` lines produced during the load did not prevent a healthy server (`artifacts/load-summary.txt`, `artifacts/health-poll.log`).
- **Single-stream 12k cold decode is 18.34 t/s (median of three; 18.18 to 18.46), prefill 743.2 t/s (514.96 to 743.45), first token 16.26 s (16.25 to 23.46).** Seed 0 was the slow one: it read 2.86 GB from disk during the request and prefilled at 515 t/s (`artifacts/analysis-S1.txt:2-12`).
- **Cells not run:** `single12k_warm`, `x4_cold`, `x4_warm`, `aider_polyglot_subset60`, `opencode_probes` (their placeholder rows were dropped from `results.jsonl`). The server had one slot, so the four-stream cells could not run on it.
- No server crash, no amdgpu ring, reset or lost message. The kernel log since launch holds seven "User Buffer Address ... already allocated by SVM" lines and one `svm_range_restore_work` workqueue warning (`artifacts/kernel-log-other.txt`).

## Sequence (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 04:42:50 | Preceding server (same flags without `--n-cpu-moe`) launched; never healthy; killed 05:03:11 | `artifacts/report-excerpt.txt:8-9` |
| 05:04:00 | Thermal/memory guard passes (margin 70.0 C, 43 G available); this server launched | `artifacts/guard.txt:1`, `artifacts/launch.sh` |
| 05:04:10 to 05:17:13 | `/health` returns 503 at 10 s polls | `artifacts/health-poll.log` |
| 05:17:23 | `/health` returns 200 at 802.5 s | `artifacts/health-poll.log` (last line) |
| after 05:17:23, before 05:17:43 | Invariant checks (10 PASS, none FAIL); 16-token warm-up request (finish `length`); exact times not recorded | `artifacts/invariants.txt`, `artifacts/warmup.json` |
| 05:17:44 | Seed 0, cold, 12k tokens: 51.2 s wall | `artifacts/client-rows.jsonl` line 1 |
| 05:18:44 | Exact repeat of seed 0 (prompt cache hit) | `artifacts/client-rows-exact-repeat.jsonl` |
| 05:19:25 | Seed 1 | `artifacts/client-rows.jsonl` line 2 |
| 05:20:25 | Seed 2 | `artifacts/client-rows.jsonl` line 3 |
| 05:21:33 | Server gone; GPUs back to 16 MiB each | `artifacts/report-excerpt.txt`, `artifacts/thermal.log` |

The seed start times are the client start timestamps (epoch seconds) converted to UTC against the recorded launch epoch (1794114240.93, equal to 05:04:00Z); the other times are as logged.

## Launch

The as-run command line is `artifacts/cmdline.txt`; `artifacts/launch.sh` is a parameterised copy of the launcher (the as-run launcher was invoked as `launch.sh "$RUN_DIR" F4_ncmoe4 32768 1 "--n-cpu-moe 4"`). The environment set `HIP_VISIBLE_DEVICES=0,1`; `HSA_ENABLE_SDMA` was not set by the launcher.

## Benchmark commands

`artifacts/bench-commands.txt`: `bench_conc.py` with `--prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --cold --no-think`, one call per seed, each call run with a 580 s timeout. All calls exited 0 (`artifacts/bench-rc.txt`). The client script itself is not in this repository.

Unit note: the `_gib` keys in `results.jsonl` are the load-log buffer sizes in MiB divided by 1024 (ROCm0 21884.66 MiB to 21.37 GiB, ROCm1 26044.00 to 25.43, embedding table 27465.95 to 26.82, MoE host buffer 3850.00 to 3.76, other host buffer 497.31 to 0.49). `disk_read_gb*` keys stay decimal GB (sectors read x 512 / 10^9).

## Differences from procedure

- One slot of 32768 tokens instead of four slots of 49152 (`-np 1 -c 32768`). Context and slot count are cells of the protocol; the single-stream cell is measured on a smaller context than the protocol prescribes.
- The exact-prompt repeat of seed 0 was sent between seed 0 and seed 1, so seeds 1 and 2 followed it. It is a separate row and not a protocol cell.
- Seeds 1 and 2 were sent as further cold prompts. No warm cell (primer plus three cached seeds) was run.
- The server was launched with 42.87 GiB of page cache already populated by the preceding server's load of the same model files, so the load time is not a cold-cache load and is not comparable to loads that started from an empty cache.
- Thermal guard before the launch and before every seed: passed (smallest margin 62.0 C, `artifacts/guard.txt`). A GPU 1 reading of THROTTLED occurred in 1 of 36 per-GPU readings, during seed 0 at 05:18:04Z, with 245 W socket power (`artifacts/thermal.log:21`). The operator's report states that no throttling was observed (`artifacts/report-excerpt.txt:49`); the log is followed here.

## Not recorded

- The per-request prompts (only their sha256 and a corpus checksum listing, `artifacts/corpus-sha.txt`).
- Model file hashes (the invariants note the model sha256 was not re-hashed; `artifacts/report-excerpt.txt:47`).
- The benchmark client and the wait/monitor scripts.
- Process environment (`/proc/<pid>/environ`) of the server.
