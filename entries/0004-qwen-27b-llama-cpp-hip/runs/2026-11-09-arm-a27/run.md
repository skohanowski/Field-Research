---
status: aborted
---

# llama.cpp HIP, Qwen3.8-27B Q4_K_XL, MTP, four slots, one GPU (aider cell stopped by a time cap)

Run status is `aborted`: the aider cell was stopped by a wall-clock cap with 59 of 60 exercises finished and the client exited 137 (`results.jsonl:3`, `artifacts/aider-run-end.txt`). The single-stream cells and the OpenCode probes were not run and have no rows in `results.jsonl`. The two four-stream cells finished and are `unverified`. The server did not crash.

## Purpose

One arm of a quality and concurrency comparison made on 2026-11-09: the Qwen3.8-27B Q4_K_XL model with MTP speculative decoding (3 drafts), served by the llama.cpp HIP build with four slots of 49152 tokens on the second of two V620 GPUs. The run covers the four-stream cells and the 60-exercise aider subset of [method](../../../../method/README.md). The build is source commit `6ef57cca`, the same as the Flash-Next runs of the same day. How this run differs from the other MTP runs of this entry is stated in the entry [README](../../README.md).

## What is missing

- **Single-stream cells.** No data exists and no record shows whether the cells were executed; `results.jsonl` has no rows for them.
- **OpenCode probes.** None run as part of this run's measurement and no output is held; `results.jsonl` has no row for them.
- **Environment capture.** None was made; see `environment.md`.
- **Aider summary.** The `--stats` step runs after `benchmark.py` returns; the container was stopped first, so no stats file exists. Token and user-ask totals were summed from the 59 result files.
- **Reason for the cap.** The time cap that stopped the aider run (6027 s after the start) is applied by the watcher and its value is not documented in the run's files.
- **Not copied.** The server log (2.6 MB, excerpts in `artifacts/server-log-excerpts.txt`), the aider run log (5.5 MB), the 30-second sampler log (summarised in `artifacts/health-thermal.txt`), the raw `bench_*.jsonl` files (reduced to `artifacts/client-rows.jsonl`; the dropped fields are per-chunk timestamps) and the per-exercise chat histories.
- **Not hashed.** The model file was not re-hashed (`artifacts/invariants.txt`). Whether the aider model-settings file was identical to the copy excerpted here was not checked.

## Differences from procedure

- One GPU is used (`HIP_VISIBLE_DEVICES=1`, PCI address 0000:02:00.0 in the server log); the first card was idle (16 MB used at every sampler reading, `artifacts/health-thermal.txt`).
- The start-to-start gap before launch is not recorded for this run. The launcher enforces the method's 900 s minimum; the value it read is not saved. The thermal guard read a margin of 70.0 C before launch and 34.0 to 66.0 C before each four-stream call (`artifacts/health-thermal.txt`).
- The guard ran every 5 minutes during the aider run and read a margin down to 22.0 C (10:31:12Z), the smallest of the run (`artifacts/health-thermal.txt`).
- Cold and warm four-stream cells use the method's parameters: 12000-token prompts, 400 output tokens, seeds 0 to 2 cold, seed 0 primer plus seeds 1 to 3 warm (`artifacts/bench-commands.txt`).
- The server listened on all interfaces (`--host 0.0.0.0`); the launcher defaults to `localhost`.
- No `--kv-unified`; with explicit `-np 4` the build allocates 49152 tokens per slot (`artifacts/server-log-excerpts.txt:170-177`).
- One server instance served the four-stream cells and the aider run.

## Outcome

Failures first.

- **Aider, `aborted`.** The watcher stopped the aider container at 10:41:13Z (`artifacts/aider-watch.log:104`). 59 of 60 exercises have a result: 31 passed within two tries (52.5 percent of 59) and 10 on the first try (16.9 percent). The exercise without a result is go/pov, the only one in process from 10:29:12Z to the stop (`artifacts/aider-watch.log:91-104`); the last result file was written at 10:28:46Z. One error output (an aider request of 496424 tokens that the server rejected as exceeding the 49152-token slot, `artifacts/server-log-excerpts.txt:19232`), 66 user asks, no malformed response, no test timeout. Mean exercise time 344.8 s. The unfinished exercise was not drawn at random, so the 52.5 percent is not a 60-exercise score. (`results.jsonl:3`, `artifacts/aider-per-exercise.tsv`)
- **Single-stream and OpenCode cells.** Not run; no rows in `results.jsonl`.
- **Four streams, warm, one slow call (`unverified`).** Seed 1 of the warm cell took 79.8 s and reached 18.5 t/s aggregate against 34 s and 45 t/s or more for seeds 2 and 3, although its prompts were cached (11040 to 11046 tokens reused, first token at 55.6 to 58.9 s). The server log holds one step of 52.7 s in that call: the next log line after a context checkpoint at 10 min 16 s of uptime is 52.7 s later, at 11 min 8 s (`artifacts/server-log-excerpts.txt:1202-1203`). The sampler read 223 W on the active card at two readings inside the step (`sampler.log` readings at 08:58:19 and 08:58:49, summarised in `artifacts/health-thermal.txt`). No stack was taken and the cause is undetermined. The medians in the results line do not show this call. (`results.jsonl:2`)
- **Four streams, cold (`unverified`).** Per-stream decode 9.2 t/s (median of 12 rows, range 4.8 to 20.3), aggregate 11.5 t/s (by seed 11.5, 11.3, 11.5), first-token p50 92.23 s pooled (range 57.5 to 116.1 s). All 12 requests completed at the 400-token limit. In each seed the four first-token times are distinct values between about 58 and 116 s, so the four streams did not start decoding together; the cause was not examined. (`results.jsonl:1`, `artifacts/x4-analysis.txt:1-26`)
- **Four streams, warm (`unverified`).** Per-stream decode 17.5 t/s (range 14.1 to 20.0), aggregate 45.1 t/s (median of 18.5, 45.9, 45.1), first-token p50 11.22 s pooled (range 8.34 to 58.85 s). (`results.jsonl:2`, `artifacts/x4-analysis.txt:28-58`)
- **Speculation.** Median draft acceptance per request 0.58 (cold) and 0.571 (warm). Cumulative over the server's life the final statistics line reports 188252 of 230209 drafted tokens accepted (81.8 percent, computed) and a mean accepted length of 3.45 (`artifacts/server-log-excerpts.txt:22656`); the aider run dominates that total and its acceptance is therefore higher than in the throughput cells.
- **Health.** `/health` returned 200 at every sampler reading after 08:48:16Z up to 11:27:32Z, the kernel-message file for the run is empty, and the server exited on request at 11:27:47Z (`artifacts/health-thermal.txt`). No crash or reset was observed. The log was not scanned for slow steps beyond the one above.

## Timeline (UTC, 2026-11-09)

| Time | Event | Source |
|---|---|---|
| 08:47:44 | Server launched | `artifacts/launch-records.txt` (epoch 1794214064) |
| 08:48:11 | `/health` 200, 27.1 s after launch | `artifacts/launch-records.txt` |
| 08:48:18 | `x4_cold` seed 0 starts | `artifacts/client-rows.jsonl:1` (epoch 1794214098) |
| 08:55:34 | `x4_warm` primer (seed 0) starts | `artifacts/client-rows.jsonl:13` |
| 08:57:57 | `x4_warm` seed 1 starts (the slow call) | `artifacts/client-rows.jsonl:17` |
| 09:00:46 | Aider run starts | `artifacts/launch-records.txt`; `results.jsonl:3` |
| 10:28:46 | Last exercise result written (59 done) | result-file times; `artifacts/aider-watch.log:91` shows 59 done at 10:29:12 |
| 10:41:13 | Time cap reached, aider container stopped | `artifacts/aider-watch.log:104` |
| 11:27:47 | Server stopped | stop record; `artifacts/health-thermal.txt` |

## Sources

Copied into `artifacts/`: `x4-analysis.txt`, `client-rows.jsonl`, `bench-commands.txt`, `cmdline.txt`, `invariants.txt`, `server-log-excerpts.txt`, `health-thermal.txt`, `launch-records.txt`, `aider-command.txt`, `aider-model-settings.yml`, `aider-per-exercise.tsv`, `aider-watch.log`, `aider-run-end.txt`, `start_server.sh` (parameterised launcher). Figures cited to records that are not copied (sampler readings) were read from the run's original files and cannot be re-checked from this folder.
