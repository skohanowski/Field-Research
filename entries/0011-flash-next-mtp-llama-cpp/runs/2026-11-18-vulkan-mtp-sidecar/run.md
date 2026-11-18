---
status: failed
---

# vulkan-mtp-sidecar

Run status is `failed`: the separate Q4_K_M MTP head loaded and drafted, the two single-stream cells completed, and in the third cell (`x4_cold`, seed 2) the server lost the Vulkan device on card 02:00.0 and aborted (`artifacts/status.txt`). The sequencer then aborted the rest of the sequence. Figures below are from the completed cells and the two completed seeds of `x4_cold`; `results.jsonl` marks the cell `failed`.

## Purpose

Ask whether llama.cpp (Vulkan (RADV), `-dev Vulkan0,Vulkan1`) serves Qwen3.8-Flash-Next UD-IQ3_XXS with MTP speculative decoding (`--spec-type draft-mtp --spec-draft-n-max 3`) when the separate self-contained head `mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf` is passed with `-md`, and how it compares with the same-day base [vulkan-base-sidecar](../2026-11-18-vulkan-base-sidecar/run.md). Started 2026-11-18 12:46 UTC, 17 min after the base.

## Differences from procedure

- Command line: the base command line plus `--spec-type draft-mtp --spec-draft-n-max 3 -md $HEAD_DIR/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf` (`artifacts/cmdline.txt`). The harness had no fallback and no retry for this run.
- Planned cells: warm-up, `single12k_cold`, `single12k_warm`, `x4_cold`, `x4_warm`, `interference_2x40k`. Run: warm-up, the first two, and seeds 0 and 1 of `x4_cold`. Not run: seed 2 of `x4_cold` (aborted), `x4_warm`, `interference_2x40k`.
- The GPU performance level was left as found, `auto` on both cards.

## What is missing

- **No kernel-log capture of the failure.** `artifacts/dmesg_other_since_launch.txt` (the sampler's copy of kernel lines newer than the launch) is empty and not copied; the sampler's last read was at 13:04:16 UTC (`artifacts/sampler.log`), before the failure, and it did not run again. No guard or stop snapshot was taken after the failure (the stop script refused, below). The kernel journal was read after the run (2026-11-18, time of reading not recorded) and its lines on an amdgpu ring timeout and reset on 02:00.0, stamped 13:04:26.887 UTC, are published as `artifacts/kernel_journal_after_run.txt`; they are in no file of the raw source. See the entry README, What went wrong.
- Not published: the head file (2.79 GB); empty files (`classify.err`, `dmesg_other_since_launch.txt`, `stopping`, `svm_ts.txt`, `warmup.done`, `watch.out`); the benchmark client and prompt corpus; the thermal publisher. `server.log` has the separator change described in the base run's folder. `artifacts/analyze.py` is the recomputation script of entry 0010, unchanged.
- No other head file, draft count or context size was tried; no HIP run exists (below).

## Outcome

- **Server start:** healthy 72.5 s after launch (base: 62.4 s). The head loaded (`artifacts/server.log` line 257 `loading draft model`, 258 its metadata with 34 tensors, 399 `offloaded 50/50 layers to GPU`, head buffer 2305.68 MiB on Vulkan1), `adding speculative implementation 'draft-mtp'` (443) and `speculative decoding context initialized` (451). The harness's own note records the context as created, correctly this time (`artifacts/run_notes.md`).
- **Memory fit step (log record only):** with the head the fit step projected 33436 MiB (32.65 GiB) for Vulkan1 against 30687 MiB (29.97 GiB) free and logged `cannot meet free memory targets` and `failed to fit params to free device memory: n_gpu_layers already set by user to 99, abort`; the server went on with the settings it was given (lines 21 to 32; the base run's fit step projected 28990 MiB for Vulkan1, no such line). No out-of-memory message appears in the log (searched for `out of memory`, `OOM`, `bad_alloc`).
- **Single stream, cold (3 requests):** first token 55.926 s (55.539 to 57.490); decode 29.85 t/s (29.49 to 30.65); drafted 1497, accepted 938 tokens (0.627). Base: 14.855 s, 31.90 t/s.
- **Single stream, warm (3 requests):** first token 5.282 s (5.251 to 5.362); decode 28.63 t/s (27.94 to 31.18); drafted 1482, accepted 927 (0.626); 11040 tokens reused. Base: 2.196 s, 31.47 t/s.
- **Four streams, cold, seeds 0 and 1 (2 calls, 8 streams, all ended at the 400-token limit):** aggregate 5.19 t/s for each call (1600 tokens in 308.34 and 308.22 s); per-stream decode 3.41 t/s (1.87 to 5.72); first token 182.98 s (90.76 to 238.26); longest gap between chunks 26.08 s; drafted 3369, accepted 2063 (0.612). The base ran three calls: 16.94, 17.82 and 16.57 t/s; its seeds 0 and 1 alone give 16.94 and 17.82. The harness summary shows these as n/a because the cell did not complete; the per-seed console output of the client reports 5.2 t/s for each seed (`artifacts/cells_x4_cold.out`), which agrees with the recomputation from `bench.jsonl`.
- **Four streams, cold, seed 2 (failed):** all four requests were sent at 13:04:14 UTC and all four returned HTTP 500 `decode() failed: vk::Queue::submit: ErrorDeviceLost` 12.8 s later (`artifacts/cells/x4_cold/bench.jsonl`, `bench_seed2.out`). The server log records `radv/amdgpu: The CS has been cancelled because the context is lost. This context is innocent.` (radv's own wording; what it blames instead is in no file), `ggml_vulkan: device lost on Vulkan1` (Vulkan1 is 0000:02:00.0 per the log's device lines; lines 1398 and 1399), `decode() failed`, then `terminate called after throwing an instance of 'vk::DeviceLostError'` (lines 1398 to 1434, the last two being the terminate message). Server-log time since process start for the device loss: 17 min 45.5 s, which is about 13:04:27 UTC given the launch at 12:46:41. No file records when the server process exited (see Stop and sequence); the client got no tokens.
- **Memory:** highest of 36 readings (30 s apart): VRAM 28.72 GiB on 01:00.0 and 29.53 GiB on 02:00.0 (recorded 29405 and 30234 MiB; the second is the reading at 62 s, before the server was healthy; later sampler readings 28.68 to 28.89 GiB; the harness's one reading right after the server became healthy at 72.5 s, `artifacts/device_resolution.txt`, was 29234 and 30297 MiB, 28.55 and 29.59 GiB); GTT 2.10 and 4.14 GiB (recorded 2154 and 4238 MiB). Beside the base run: VRAM 28.23 and 28.79 GiB; GTT 1.04 and 0.02 GiB. The last reading was 13:04:16, before the failure. No claim that these figures relate to the failure.
- **Stop and sequence:** the harness stop script found the recorded process id still answering `kill -0` at 13:04:27 UTC with a command line (`/proc/<pid>/cmdline`) that did not contain `llama-server` (an empty or unreadable one fails the same test), printed `pid ... is not a llama-server; refusing to kill` and exited 2 (`artifacts/stop.out`); the sequencer wrote an abort marker at 13:04:27 and skipped the two HIP runs (`report/ABORT_NIGHT`, `report/SUMMARY.md` under the entry's `artifacts/sidecar-test/`). Why the check failed was not examined (the process state at that moment was not recorded); no GPU idle check, `after_kill.txt` or `guard_after.txt` exists for this run.

## The guard and the failure time

The guard line before `x4_cold` seed 2 reads `guard mem=32G margin=54.0C 13:04:13 dmesg=ok` (`artifacts/cells/x4_cold/guard_runs.txt`). The guard script prints `dmesg=ok` when `dmesg` could be read (`report/` copy of `guard_on.sh` under the entry's `artifacts/sidecar-test/harness/`, lines 19 and 20) and then exits non-zero with `AMDERR` if it finds an amdgpu line with ring, reset or lost since the run's base uptime; it exited 0 and the seed started. So the guard shows only that it found no line matching its pattern at 13:04:13; it says nothing about the kernel log afterwards, and `dmesg=ok` is not a statement about the log's content. The run files date the first error to about 13:04:27 UTC (server log, client rows); the kernel journal read after the run stamps the ring timeout 13:04:26.887 UTC (`artifacts/kernel_journal_after_run.txt`), which agrees with them; an earlier analysis gave 13:04:11 UTC, which no file supports and is not used.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-18 12:46:40 | run start label=fn-vulkan-mtp |
| 2026-11-18 12:47:53 | server healthy |
| 2026-11-18 12:47:55 | single12k_cold start |
| 2026-11-18 12:51:34 | single12k_warm start |
| 2026-11-18 12:53:55 | x4_cold start (seed 0 at 12:53:56, seed 1 at 12:59:05, seed 2 at 13:04:14) |
| 2026-11-18 13:04:27 | x4_cold rc=5, stop script rc=2, run end outcome=failed |

## Sources

All files are in this run folder: `artifacts/server.log`, `artifacts/cells/*/bench.jsonl`, `artifacts/cells/x4_cold/bench_seed2.out`, `artifacts/status.txt`, `artifacts/stop.out`, `artifacts/sampler.log`, `artifacts/run_notes.md`, `artifacts/cmdline.txt`, `artifacts/timeline.log`, `artifacts/env_capture.txt`.
