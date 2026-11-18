---
status: unverified
---

# Single-slot cold 12k run, `--load-mode none`, SDMA at default, build f7591a6a0

Run status is `unverified`: `single12k_cold` finished with three of three requests ok and no failure; the five other cells of the method were not run.

## Purpose

Measure the full-offload configuration with `--load-mode none` on one slot, after the default load mode did not make the same model healthy ([entry 0003](../../README.md)). The server ran on a cold page cache (0.75 GiB cached at launch), so the load time includes reading the shards from disk.

## Differences from procedure

- One slot of 32768 tokens (`-np 1 -c 32768`), not the four slots of 49152 of the method. Only `single12k_cold` was run; `single12k_warm`, the four-stream cells, the aider cell and the OpenCode probes were not.
- Binding to the loopback address (`localhost`) with the alias `local-flash-next`; the build is f7591a6a0 (b12190), not the b12191 build of the runs in entry 0007 (`artifacts/server-log-excerpt.txt:2`).
- The cell used `--max-tokens 600` as the method states; every request stopped on its own at 508 to 539 tokens (`artifacts/client-rows.jsonl`).
- The thermal guard passed before launch (70 C margin) and before each seed (68, 64, 61 C); the margin read 60 C after the stop (`artifacts/load-and-memory.txt`).
- The start-to-start gap was enforced at 900 s from a marker file; the previous server start is not recorded in the run's files.
- The environment prefix of the recorded command line comes from the launcher text; no process environment was captured (`artifacts/cmdline.txt`).

## Outcome

- **Failures.** None. `bench_rc.txt` records exit code 0 for all three seeds; the kernel log held no line stamped after the launch and no SVM failure (`artifacts/load-and-memory.txt`).
- **Load.** `/health` returned 200 57.7 s after launch. Cumulative disk reads were 54.87 GB at that moment (65.6 percent of the 83.63 GB of shards) and 55.48 GB at the stop. The model log places 25734.67 and 26044.00 MiB on the two GPUs and 27465.95 MiB `CPU_Mapped` for the lazily read embedding table (`artifacts/server-log-excerpt.txt:10-17`). Resident size of the server process was 1.54 GiB at healthy and 2.52 GiB at the stop; the page cache held 43.2 GiB at healthy.
- **`single12k_cold` (`unverified`).** Median decode 21.06 t/s (21.00, 21.06, 21.13), first token 9.24 s (11.43, 9.22, 9.24), prefill 1308.8 t/s (1058.9, 1312.0, 1308.8); prompts of 12064 to 12068 tokens, none reused from cache (`results.jsonl:1`, `artifacts/client-rows.jsonl`). Seed 0 was slower as the table was still being read: the cumulative disk read rose by 0.55 GB by the 20:30:03 reading and by about 0.02 GB per reading afterwards (`artifacts/load-and-memory.txt`, monitor block).
- **No decode stall was observed.** The run issued one request at a time; the stall described in entry 0007 was found with four concurrent cold streams, a cell not run here.
- **Next run.** The server stopped with 42.7 GiB in the page cache, so a following server started on a warm cache; load times of the two are not comparable (see the `--load-mode dio` run, [2026-11-08-cold-12k-load-dio](../2026-11-08-cold-12k-load-dio/run.md)).

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 20:28:30 | Server launched | `artifacts/load-and-memory.txt` (start.time block) |
| 20:29:28 | `/health` 200, 57.7 s after launch | healthy.time block |
| 20:29:46 | `single12k_cold` seed 0 starts | `artifacts/client-rows.jsonl`, guard_runs block |
| 20:30:31 | Seed 1 starts | same |
| 20:31:15 | Seed 2 starts | same |
| 20:32:12 | Server stopped | stopped.time block |

## Sources

Copied into `artifacts/`: `cmdline.txt`, `start_server.sh` (parameterised), `bench-commands.txt`, `client-rows.jsonl` (the three client rows without their chunk logs), `load-and-memory.txt` (launch, health, memory, disk-read, guard, monitor and kernel-log records), `server.log` (whole), `server-log-excerpt.txt`, `thermal.log`.
