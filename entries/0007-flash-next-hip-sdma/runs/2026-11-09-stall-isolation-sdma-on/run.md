---
status: aborted
---

# Stall isolation: two fresh servers hung under cold four-stream load, and a standalone copy reproducer (aborted)

Run status is `aborted`: both server instances (E1, E1b) stopped logging about 20 s after the first cold four-stream call began and did not recover, so no stream finished (`results.jsonl:1-2`). The standalone reproducer ran five arms to completion with no hang. The cell `x4_cold` is the only cell with data; the other cells were not run and have no lines.

## Purpose

Determine whether the stall of the aider runs ([first attempt](../2026-11-09-first-attempt/), [second attempt](../2026-11-09-second-attempt/)) occurs without the aider client, the monitoring loop and the aider workload, on a freshly started server with the same four-slot flags and the SDMA setting unset. The matching servers with `HSA_ENABLE_SDMA=0` (E2, E2b) are [the SDMA-off stall-isolation run](../2026-11-09-stall-isolation-sdma-off/).

## Differences from procedure

- Two server starts (E1 at 11:52:48Z, E1b at 12:23:00Z), each loaded with a loop of cold four-stream calls (`artifacts/loadloop.sh`). Each loop's first call hung, so one call per server exists (`artifacts/E1-loadloop.log`, `artifacts/E1b-loadloop.log`).
- No monitoring loop and no aider client. A controller sampled the server every 10 s and tried four outside actions in turn after a 120 s un-kicked wait (`artifacts/E1-events.log`, `artifacts/E1b-events.log`). A launch at 11:52:31Z failed on an argument error before any server started (`artifacts/E1-failed-attempt.txt`).
- The standalone reproducer (`artifacts/sdma-repro/`) is a HIP program, not a llama.cpp server; its arms include one with SDMA off (A2). It belongs to this run because it was written to reproduce the SDMA-on stall; its results are in the entry README (Results table).
- The server command line equals the second attempt's apart from the environment prefix (`artifacts/E1-argv_launched.txt`); the process environment read after launch holds `HIP_VISIBLE_DEVICES=0,1` only (`artifacts/E1-env_seen.txt`, `artifacts/E1b-env_seen.txt`).

## Outcome

Failures first.

- **E1, `aborted`.** The server was healthy at 11:53:36Z and the first call began at 11:53:47Z. The main thread logged its last line (373) while a third slot began a 12072-token prompt and another slot had processed 8408 tokens of its own; a stall was detected at 11:54:27Z. It survived 120 s un-kicked and four outside actions of 40 s each (`artifacts/E1-events.log`). One of four streams produced a first token, at 17.58 s; none finished (`artifacts/E1-client-rows.jsonl`). The hung main thread was in state R, with about 500 user-mode ticks in 5 s and other threads sleeping (`artifacts/E1-e4_capture.log`).
- **E1b, `aborted`.** Same shape on a fresh server: healthy at 12:23:52Z, stall detected 12:24:32Z, same last server-log line (373), 8414 tokens processed on the other slot, no recovery through the same four actions (`artifacts/E1b-events.log`). One of four streams produced a first token, at 17.46 s; none finished.
- **Stack.** The call chain of the hung main thread is `hipStreamSynchronize` under `ggml_backend_cuda_buffer_set_tensor`; the perf data are not kept here (`artifacts/perf-stack-excerpt.txt`).
- **Reproducer.** Five arms of 900 s completed with no hang, including the SDMA-on arms (`artifacts/sdma-repro/A*-repro.log`), so it provides no positive control.

## Sources

Copied into `artifacts/`: `launch.sh` and `loadloop.sh` (parameterised copies, not the as-run files), `experiments-timeline.txt`, per-server files `E1-*` and `E1b-*` (argv, environment, events, controller samples and state, load-loop log, client rows, capture of the hung process), `E1-E1b-server-log-tail.txt`, `E1-E1b-server-log-head.txt`, `E1-failed-attempt.txt`, `perf-stack-excerpt.txt`, and `sdma-repro/` (reproducer source, build script and the logs of the five arms).
