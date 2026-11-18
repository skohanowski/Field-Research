---
status: aborted
---

# First four-slot attempt: four-stream cells, then an aider run that stalled (aborted)

Run status is `aborted`: the aider cell produced no result and was stopped after the server stalled about 21 s into it (`results.jsonl:3`). The two four-stream cells finished and are `unverified`. No single-stream cell or OpenCode probe data exists for this run, so `results.jsonl` has no lines for them.

## Purpose

Four-slot measurement of the configuration with SDMA at its default: the cold and warm four-stream cells followed by the 60-exercise aider subset on one server instance.

## Differences from procedure

- No single-stream cell: the run's files contain no single-stream data, and whether the cells were executed is not recorded.
- A 30 s monitoring loop ran beside the server (`../2026-11-09-second-attempt/artifacts/analysis/monitor_c3.sh`); a watch loop recorded exercise counts and `tokens_predicted_total` once a minute from the aider start (`artifacts/aider-watch.log`).
- Four-stream cells follow the protocol's parameters (12000-token prompts, 400 output tokens, seeds 0 to 2 cold, a seed 0 primer and seeds 1 to 3 warm; `artifacts/bench-commands.txt`).
- The server started with 38.1 GiB in the page cache (`artifacts/launch-records.txt`), so it was not a cold-cache load. Guard margins were 66 C at launch and 56 to 64 C before the seeds (`artifacts/guard-runs.txt`).
- The aider start time is the file time of the command record (04:49:33Z); the first watch line is 04:50:01Z.
- Exit code 137 of the aider run is the stop of its container by hand at 05:13:24Z, not a crash of the benchmark. The server ignored SIGTERM and was killed at 05:14:57Z (`artifacts/stall-evidence.txt`).

## Outcome

Failures first.

- **Aider, `aborted`.** 0 of 60 exercises produced a result file; the log ends after the four benchmark threads had added the files of their first exercises to the chat (`artifacts/aider-run-tail.txt`). The run lasted 1431 s (exit 137). `tokens_predicted_total` read 11163 on every one-minute watch line from 04:50:01Z to 05:10:16Z (`artifacts/aider-watch.log:2-22`).
- **Stall.** The server's main thread logged nothing after server time 21:38.954 (`artifacts/server.log:1682`, about 04:49:54Z; the 20 later lines are written by the HTTP thread), when slot 0 had finished its 1083-token prompt and slots 1 to 3 had processed 450, 477 and 596 of 1478, 1505 and 1320 prompt tokens (`artifacts/server.log:1633,1640,1647,1672-1682`). The slot snapshots list 510, 532 and 1316 as `n_prompt_tokens` for slots 1 to 3, which does not match the log; the cause is unknown. Two metric snapshots 63 s apart (05:11:44Z, 05:12:47Z) show `n_decode_total` 2881 and 4 requests in processing in both; the four slots show the same counters in both slot snapshots. The main thread was in state R at 99.9 percent CPU with 22 threads, the other threads sleeping. GPU power read 8 and 18 W in every sampler reading from 04:50:24Z to 05:14:30Z (`artifacts/stall-evidence.txt`). No stack could be taken (`perf` was refused by the kernel setting). Cause not established; the stall-isolation experiments are in `../2026-11-09-stall-isolation-sdma-on/artifacts/`.
- **Four streams, cold (`unverified`).** Per-stream decode 5.04 t/s median (range 2.42 to 14.43), aggregate 7.19 t/s median, first token 126.43 s pooled median (17.32 to 195.06 s). The calls took 182.9, 222.5 and 222.8 s. All 12 requests ran to 400 tokens. Per-stream decode was bimodal (8 streams at 2.4 to 5.2 t/s, 4 at 12.7 to 14.4 t/s). Twenty intervals above 15 s separate main-thread log lines during the pre-stall period, of which a four-stream cold prefill accounts for part (`results.jsonl:1`, `artifacts/x4-analysis.txt:3-24`, `artifacts/stall-gaps-first-attempt.txt`).
- **Four streams, warm (`unverified`).** Per-stream decode 14.42 t/s median (13.88 to 14.66), aggregate 47.14 t/s median (33.04, 47.14, 49.01 by seed), first token 5.38 s median (3.85 to 20.78 s); 11040 to 11046 prompt tokens reused per row, so the cell is warm by protocol rule 4. Seed 1 took 48.4 s against 32.8 and 32.6 s for seeds 2 and 3 (`results.jsonl:2`, `artifacts/x4-analysis.txt:29-58`).

## Timeline (UTC, 2026-11-09)

| Time | Event | Source |
|---|---|---|
| 04:28:15 | Server launched | `artifacts/launch-records.txt` |
| 04:29:10 | `/health` 200, 55.1 s after launch | same |
| 04:29:19 | `x4_cold` seed 0 starts | `artifacts/guard-runs.txt`, `artifacts/client-rows.jsonl` |
| 04:41:24 | `x4_warm` primer (seed 0) starts | `artifacts/client-rows.jsonl` |
| 04:46:00 | `x4_warm` first measured seed starts | same |
| 04:49:33 | Aider command written | `artifacts/aider-command.txt` (file time) |
| about 04:49:54 | Last main-thread log line before the stall | `artifacts/server.log:1682`, `artifacts/stall-evidence.txt` |
| 05:11:44, 05:12:47 | Metric and slot snapshots | `artifacts/stall-evidence.txt` |
| 05:13:24 | Aider container stopped | same |
| 05:14:57 | Server killed after ignoring SIGTERM | same |

## Sources

Copied into `artifacts/`: `cmdline.txt`, `invariants.txt`, `launch-records.txt`, `start_server.sh` (parameterised), `bench-commands.txt`, `client-rows.jsonl` (24 client rows without chunk logs), `x4-analysis.txt`, `guard-runs.txt`, `aider-command.txt`, `aider-watch.log`, `aider-run-tail.txt`, `stall-evidence.txt`, `stall-gaps-first-attempt.txt`, `kernel-log-excerpt.txt`, `server.log` (whole, one comment line added).
