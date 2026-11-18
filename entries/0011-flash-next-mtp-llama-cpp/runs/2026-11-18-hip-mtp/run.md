---
status: failed
---

# hip-mtp

Run status is `failed`: the server exited during load, about 62 s after launch, and no cell ran (`artifacts/status.txt`). Nothing was measured; the rows in `results.jsonl` are one failed server launch and the planned cells as `not-run`.

## Purpose

Ask whether llama.cpp (HIP, `HIP_VISIBLE_DEVICES=0,1`, `HSA_ENABLE_SDMA=0`) can serve Qwen3.8-Flash-Next UD-IQ3_XXS with MTP speculative decoding (`--spec-type draft-mtp --spec-draft-n-max 3`). The command line is the one used for the same model in [entry 0008](../../../0008-flash-next-backends-compared/) with `--spec-type none` replaced by the MTP flags (a token-by-token diff of the two `cmdline.txt` files shows no other difference). Planned cells: warm-up, `single12k_cold`, `single12k_warm`, `x4_cold`, `x4_warm`, `interference_2x40k`.

## Differences from procedure

- No cell ran; there is no warm-up request, no client call and no thermal snapshot during a call.
- The harness had no fallback for this run: a failed MTP start was to be recorded as failed (the harness script says "NO fallback and no retry" for Flash-Next MTP runs). No retry was made.
- The GPU performance level was left as found, `auto` on both cards (`artifacts/env_capture.txt`).

## What is missing

- The model file was not inspected independently (no tensor listing, no hash); the claim that it has no MTP layers is the server's, not checked here.
- No other Flash-Next file or quantisation was tried, and no other draft count.
- No separate MTP head file was passed (`-md`); the publisher of the GGUF documents one, and it was tested in a second test the same day (see the entry README, "What is tested now and what is not").
- Not published: the 300-line kernel-log tail of the failure evidence folder (`evidence/dmesg.tail300` of the source run), which holds boot-time lines with a machine journal identifier and a local command line and shows nothing about the failure: the kernel messages recorded since launch are empty (`artifacts/dmesg_other_since_launch.txt` is empty and not copied). Empty source files (`health.txt`, `metrics.txt`, `slots.json`, `last_bench_out.txt`) are not copied. `evidence/server.log.tail500` repeats `artifacts/server.log` and is not copied.
- The harness run note (`artifacts/run_notes.md`) is published as written apart from path and host-name replacement; it contains the statements corrected below. In the server log the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.

## Outcome

- **Server start: failed.** Launched at 00:20:38Z; the log records the MTP failure at 0:51.953 (minutes:seconds since the process started) and `exiting due to model loading error` about a millisecond later (`artifacts/server.log` lines 253 to 258). The harness polled `/health` every 10 s: 503 five times (2.0 to 42.3 s), 000 at 52.4 s, then "server died" at 62.4 s (exit 14). `/health` never answered 200 (`artifacts/health_poll.log`).
- **The log lines that show why** (published form, `artifacts/server.log`):

```
253: 0:51.953.295 I common_speculative_init_result: creating MTP draft context against the target model '$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf'
254: 0:51.953.302 W llama_init_from_model: context type MTP requested but model doesn't contain MTP layers
255: 0:51.953.302 E common_speculative_init_result: failed to create MTP context
256: 0:51.953.336 E srv    load_model: failed to create MTP context
258: 0:51.954.513 E srv  server_run_i: exiting due to model loading error
```

- **Earlier in the same log** (line 22): `W operator(): failed to measure the memory of the extra model, fitting without it: failed to create llama_context from model`. The message names an "extra model" during memory fitting; whether it is related to the later failure was not examined.
- **Memory:** the two sampler readings (2 s and 32 s after launch) were 25989 and 26275, then 25989 and 26299 on a label of mb for cards 01:00.0 and 02:00.0 (read as MiB); after the exit both cards read 16 (`artifacts/sampler.log`, `artifacts/after_kill.txt`).
- **Health after the exit:** the kernel messages recorded since launch were empty; the thermal guard before launch and after the stop passed (`artifacts/guard_before.txt`, `guard_after.txt`).

## The harness note on the MTP context

Lines 10 to 12 of `artifacts/run_notes.md`, as published:

```
mtp evidence (server.log): 0 init line(s), 1 'creating MTP draft context' line(s); this llama.cpp build has no 'draft-mtp: statistics' log line (checked with strings on libllama-common.so and libllama-server-impl.so of both builds), so drafted-token evidence is only draft_n > 0 in the result rows (see below for 27B-fn runs)
MTP draft context created (server.log 'creating MTP draft context' lines: 1): yes
result rows with drafted tokens above zero (field draft_n in cells/*/bench.jsonl): 0 of 0 rows have draft_n > 0 (no rows)
```

Correction: the line the harness counted, `creating MTP draft context against the target model`, is the log line of the attempt (line 253). The next three lines of the log (254 to 256) say the context type was requested but the model has no MTP layers, and that creating the context failed. In the 27B runs of [entry 0010](../../../0010-qwen-27b-llama-cpp-backend-and-gpu-count/) the same attempt line is followed by `llama_context: constructing llama_context`, `adding speculative implementation 'draft-mtp'` and, later, `speculative decoding context initialized`; here it is followed by the failure lines, and neither of the last two appears anywhere in this log. So the context was not created, the note's "yes" is wrong, and "0 init line(s)" in the same note is the accurate half. The same note line also says this build has no `draft-mtp: statistics` log line; the 27B logs of entry 0010 contain 37 to 41 such lines per run (this log has none, and no request was served). The note's result-row count ("0 of 0 rows have draft_n > 0 (no rows)") is also correct and means no request was made.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-18 00:20:37 | run start label=fn-hip-mtp cap_epoch=1794966997 |
| 2026-11-18 00:20:40 | start_llama.sh rc=0 |
| 2026-11-18 00:21:40 | wait_llama.sh rc=14 |
| 2026-11-18 00:22:22 | stop_llama.sh rc=0 |
| 2026-11-18 00:22:22 | run end outcome=failed (script rc=0) |

## Sources

All files are in this run folder: `artifacts/server.log`, `artifacts/mtp_log_lines.txt` (the harness's own grep of the log), `artifacts/wait.out`, `artifacts/health_poll.log`, `artifacts/status.txt`, `artifacts/ABORT`, `artifacts/cmdline.txt`, `artifacts/env_capture.txt`.
