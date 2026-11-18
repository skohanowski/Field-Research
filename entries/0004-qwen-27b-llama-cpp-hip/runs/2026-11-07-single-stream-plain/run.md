---
status: unverified
---

# Single stream at 12k on the second GPU, with a llama-bench reference

## Purpose

Single-stream prefill and decode rates of the plain (no speculative decoding) configuration at a 12000-token cold prompt on the second card (GPU1) of the machine with the pinned build.

## Differences from procedure

- Slots and context: one slot with a 196608-token context (`artifacts/cmdline.txt`); the method compares 4 slots of 49152 tokens. See `../../procedure.md`, section `plain`.
- Output limit 600 tokens, as in the method. Only the cold single-stream cell was run.
- The bench client's command line was not saved. Its parameters are read from the rows (`artifacts/bench-rows.jsonl`): one stream, cold, 12002 estimated prompt tokens, 600 tokens maximum, one fresh prompt per request. The summary report states `--no-think` for this run (`artifacts/report-excerpts.txt`).
- The server's device environment is not captured in the run folder. The wrapper that started the server selects the card with `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES` set to the card's device id; the wrapper is not part of this repository, and the server log shows exactly one device (ROCm0, `artifacts/invariants.txt`).
- The loopback address in the recorded command line (`--host`) is written as `localhost` in the copied files.

## Outcome

Failures and gaps first.

- Five method cells were not run: `single12k_warm`, `x4_cold`, `x4_warm`, `aider_polyglot_subset60` and `opencode_probes`; `results.jsonl` has no rows for them.
- No process failed. The server reached health 10 s after launch, all three requests returned status `ok`, and llama-bench exited with code 0 (`artifacts/llama-bench.txt`).
- The kernel log held 3276 `amdgpu: SVM mapping failed, exceeds resident system memory limit` lines from 22:27:04 to 22:33:25 UTC, before this run's first process, and no other amdgpu error, fail or reset line (`artifacts/dmesg-excerpt.txt`). The summary report states that no new line appeared during the run (`artifacts/report-excerpts.txt`); the kernel log itself was not copied after the run.
- An IQ3_XXS model download of about 60 MB/s and a deletion of an unrelated checkpoint ran on the machine's disk during the run (`artifacts/report-excerpts.txt`). The model was GPU-resident, so the effect is limited to disk I/O; its effect on the measurements was not tested.

Measurements (cells `unverified`; `results.jsonl`):

- Not a cell: a llama-bench call, a different binary run without the server's projector and KV-cache flags (8 threads, all layers offloaded), is not the configuration of this entry and has no line in `results.jsonl`. Its output is kept (`artifacts/llama-bench.txt`); its figures are not reported.
- Served, 12k cold, three requests: prefill median 431.8 t/s (431.0 to 436.6), decode median 19.35 t/s (19.33 to 19.35), first-token time median 28.14 s (27.72 to 28.18). Completion lengths 482, 482 and 452 tokens, all finishing with `stop`; no reasoning chunks (`artifacts/bench-rows.jsonl`, `artifacts/analysis.txt`).
- The monitor snapshots in `artifacts/thermal.log` show a GPU1 junction reading of 28 C after load and a peak of 57 C, with a power reading of 187 W at the peak. The summary report gives 58 C and 218 W from a sampler whose log is not copied.

## Timeline (UTC, 2026-11-07)

| Time | Event | Source |
|---|---|---|
| 22:46:22 | Pre-run checks: guard pass, two gfx1030 devices listed | not copied (the pre-run sanity listing) |
| 22:46:36 to 22:48:29 | llama-bench | `artifacts/llama-bench.txt` |
| 23:01:47 | Server launched | `artifacts/timestamps.txt` |
| 23:01:54 | Health 200, about 10 s after launch | `artifacts/timestamps.txt` |
| 23:02:14 | Warm-up request (16 tokens, 19.68 t/s) and first measured request start | `artifacts/warmup.json`, `artifacts/bench-rows.jsonl` |
| 23:04:53 | Last measured request ends | `artifacts/bench-rows.jsonl` |
| 23:04:59 | Server gone; VRAM back to 16 MB on both cards | `artifacts/timestamps.txt` |

## Sources

All files in `artifacts/` were copied from the run's raw files and scrubbed (paths replaced by `$MODEL_DIR`, `$LLAMA_SRC`, `$WORK` and `${RUN_DIR}`; loopback address written `localhost`; the first dot of server-log uptime stamps beginning `10.` written as a colon). `bench-rows.jsonl` omits the per-chunk timing arrays of the original rows. `props.json` is the server's `/props` reply after load. `start_server.sh` is a parameterised reconstruction of the launch line, not the as-run wrapper.
