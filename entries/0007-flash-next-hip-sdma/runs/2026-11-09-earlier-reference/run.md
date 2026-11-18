---
status: aborted
---

# Earlier run: llama.cpp HIP, SDMA disabled, lazy table loading (aborted by a server segfault)

Run status is `aborted`: the aider cell did not finish. The server died with a segfault 110.2 min after launch, 55 of 60 exercises had finished, and the client exited 137 (`results.jsonl:3`, `artifacts/crash-evidence.txt:8,12`). No data exists for the single-stream cells or the OpenCode probes, so `results.jsonl` has no lines for them. The two four-stream cells finished and are `unverified`.

## Purpose

First measurement of this configuration, made on 2026-11-09 as the validation arm of a quality and concurrency comparison: the llama.cpp HIP server with `HSA_ENABLE_SDMA=0` and `--lazy-mode on`, on two V620 GPUs. The purpose in that report was to test whether disabling SDMA avoids a stall that two SDMA-on runs showed; the stall question is outside this folder. The run is kept as the reference against which the matrix rerun ([entry 0008, `2026-11-10-matrix-hip-sdma-off`](../../../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/)) was made.

## What is missing

- **Single-stream cells.** No single-stream data exists for this run and the report has none for this configuration. Whether the cells were executed is not recorded.
- **OpenCode probes.** The report states probes ran on a different model only (`artifacts/report-excerpts.txt`, REPORT.md:10). None ran here.
- **Environment capture.** None was made; `environment.md` holds only the fragments in the run's own files. The HIP runtime is known only from the crash line.
- **Crash diagnostics.** No core file, backtrace or debugger output. The report calls the cause untested.
- **Copies not kept in this folder.** The server log (2.2 MB), the sampler log, the aider run log and the aider model-settings file are not copied. Statements about their content in this folder rest on the report excerpts and the lines quoted in `artifacts/`.
- **Aider summary.** `benchmark.py --stats` was never produced because the client was killed. User asks, error outputs and token counts are summed from the 55 per-exercise result files instead (`artifacts/aider-per-exercise.tsv`, columns 5 to 8).
- **Start times.** Present for the four-stream cells (client row start epochs, `artifacts/x4-analysis.txt:59`) and the aider run (a start-time file, 13:08:08Z). Not present for single-stream cells, which have no data. End times of the four-stream cells are not recorded; only file times of the per-seed outputs exist and are not used.

## Differences from procedure

- Whether the protocol's cool-down rule was met is not recorded: the gap since the previous server stop is unknown. A thermal guard reading preceded each four-stream call (margins of 46.0 to 64.0 C in the run's guard file, not copied).
- Cold and warm four-stream cells use the protocol's parameters (12000-token prompts, 400 output tokens, seeds 0 to 2 cold, seed 0 primer plus seeds 1 to 3 warm, `artifacts/x4-analysis.txt:1,27`).
- The server command line, binary hash, source commit, shard sizes and slot layout equal the rerun's, compared line by line after replacing paths with variables (`artifacts/cmdline.txt`, `artifacts/invariants.txt` against the rerun's `artifacts/cmdline.txt` and `artifacts/invariants.txt`). The comparison was made by reading both files. The only visible differences are the working directories and the environment capture around the launch.
- The aider command equals the rerun's apart from the results mount and the loopback address spelling (`artifacts/aider-command.txt`). The model-settings file is not compared.
- One server instance served the four-stream cells and the aider run (server launch 12:59:54Z, aider start 13:08:08Z).

## Outcome

Failures first.

- **Aider, `aborted`.** 55 of 60 exercises produced a result. Within two tries 41 passed (74.5 percent of the 55 finished) and 18 passed on the first try (32.7 percent). Exercises not run: cpp/circular-buffer, cpp/diamond, javascript/twelve-days, rust/nucleotide-codons, rust/word-count. Counts were recomputed from the 55 per-exercise result files (`artifacts/aider-per-exercise.tsv`) and equal the report (`artifacts/report-excerpts.txt`, REPORT.md:43). No malformed response in any of the 55. Mean exercise time 421.9 s; one exercise (go/connect) took 5817 s and failed. The 5 exercises not run were not drawn at random, so the 74.5 percent is not a 60-exercise score. The aider log holds 3 client timeout messages (`run.log:13800,31487,45730`) and the server log 9 `cancel task` lines about 10 minutes apart, from 21 to 101 minutes after launch (`artifacts/request-timeouts.txt`); the quality report attributes all 9 to one slot and one 4787-token prompt cancelled 599.1 to 601.0 s after launch, and reads them as replies that outlasted the client limit, not as the stall (`artifacts/request-timeouts.txt`, REPORT.md:122). The cancelled requests and the timeouts are not part of the exercise counts above and their effect on the 55 results is not examined. (`results.jsonl:3`)
- **Crash.** Segfault in `libamdhip64.so.7.16.26385` at 14:50:06Z on 2026-11-09, 110.2 min after launch; the last exercise completed at 14:49:21Z, 101.2 min after the aider run started. The client logged 40 connection-error messages after the crash and exited 137 with a wall of 6352 s, of which about 4 min is post-crash retrying (`artifacts/crash-evidence.txt`). One run: no inference about crash frequency.
- **Single-stream and OpenCode cells.** No data exists; no `results.jsonl` lines.
- **Four streams, cold (`unverified`).** Per-stream decode 10.9 t/s (median of 12 rows, range 7.6 to 13.9), aggregate 23.0 t/s (by seed 23.0, 23.2, 22.5), first-token p50 31.24 s pooled (range 15.41 to 40.61 s). All 12 requests completed; one stopped at 330 of 400 tokens. (`results.jsonl:1`, `artifacts/x4-analysis.txt:1-25`)
- **Four streams, warm (`unverified`).** Per-stream decode 13.8 t/s (range 13.1 to 13.8), aggregate 47.0 t/s (by seed 46.2, 47.0, 47.3), first-token p50 4.85 s pooled (range 3.89 to 5.64 s). 11040 to 11046 prompt tokens reused per row, so the cell is warm. (`results.jsonl:2`, `artifacts/x4-analysis.txt:27-56`)
- **Agreement with the report.** The report's values for both cells (10.9 / 23.0 / 31.2 s and 13.8 / 47.0 / 4.8 s, REPORT.md:115-116) agree with the run's own analysis file within rounding. These two cells are therefore not taken from the report alone: the run's own analysis output was read. That is a cross-check, not verification: the output belongs to the same run, and the raw client rows behind it were not recomputed (only their start times were read).

## Timeline (UTC, 2026-11-09)

| Time | Event | Source |
|---|---|---|
| 12:59:54 | Server launched | `artifacts/launch-records.txt` (epoch 1794229194); `artifacts/crash-evidence.txt:17` |
| 13:00:50 | `/health` 200, 55.6 s after launch | `artifacts/launch-records.txt` |
| 13:01:01 | `x4_cold` starts | `artifacts/x4-analysis.txt:59` (epoch 1794229261) |
| 13:04:47 | `x4_warm` primer (seed 0) starts | `artifacts/x4-analysis.txt:59` |
| 13:05:57 | `x4_warm` first measured seed starts | `artifacts/x4-analysis.txt:59` |
| 13:08:08 | Aider run starts | `artifacts/launch-records.txt`; `artifacts/report-excerpts.txt` (REPORT.md:120) |
| 14:49:21 | Last exercise completes (55 done) | watcher log line 111 as cited at REPORT.md:120 |
| 14:50:06 | Server segfault | `artifacts/crash-evidence.txt:8` |
| 14:54:21 | Aider container gone | `artifacts/launch-records.txt` (last line of the watcher log) |

## Sources

Copied into `artifacts/`: `report-excerpts.txt` (quality report lines 10, 17, 26, 27, 43, 109, 113-116, 118, 120, 124, 137); `x4-analysis.txt` (the run's four-stream analysis); `cmdline.txt`, `invariants.txt`, `sdma_env.txt`, `aider-command.txt` (scrubbed); `launch-records.txt` (start, health, memory and aider start records); `server-log-load-lines.txt` (model buffer lines); `aider-per-exercise.tsv` (recomputed from the 55 per-exercise result files); `crash-evidence.txt` (kernel log tail, client log end, server log end); `request-timeouts.txt` (report line 122, the three client timeout lines and the nine server cancel lines); `shared55-comparison.tsv` (outcomes of this run and the three llama.cpp matrix runs on the same 55 exercises). Figures cited to files that are not copied (health poll, watcher log, guard file, launch record) were read from the run's original files and are given as read; they cannot be re-checked from this folder.
