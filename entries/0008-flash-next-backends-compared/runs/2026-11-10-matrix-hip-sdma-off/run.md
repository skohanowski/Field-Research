---
status: unverified
---

# Matrix run: llama.cpp HIP, SDMA disabled, lazy table loading (rerun)

Run status is `unverified`: five cells were measured and none was independently checked; one cell (`opencode_probes`) is `not-run`.

## Purpose

Last of four configurations measured in the Qwen3.8-Flash-Next IQ3_XXS backend matrix on two V620 GPUs. The run is a rerun of a configuration that an earlier run had left unfinished: the llama.cpp HIP server with `HSA_ENABLE_SDMA=0` and `--lazy-mode on` (embedding table memory-mapped and read on demand). It covers the protocol's cells: single stream (cold and warm), four streams (cold and warm), the 60-exercise aider subset and the OpenCode probe set.

## Differences from procedure

- `opencode_probes` was not run. It is documented: a note written 07:30:30Z states that the OpenCode binary and probe harness were not on the machine that ran the server (`artifacts/opencode-status.txt:1`).
- Start-to-start gap before this launch: 3 h 42 min 45 s; guard margin at launch 60.0 C (`../../procedure.md`).
- The launcher in `artifacts/` is a parameterised copy, not the as-run script. The recorded command line is `artifacts/cmdline.txt:1`.
- The benchmark client, thermal publisher and guard script are not in the folder, so the cells cannot be repeated from this folder alone.
- An earlier run of this configuration, aborted by a server crash, is recorded in `../../../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/` (entry 0007). Its command line, binary hash, source commit and shard sizes were compared with this run's in that folder's `run.md` ("Differences from procedure").

## Outcome

Not run: the OpenCode probes (`results.jsonl:6`). No cell was aborted. Every measured figure is `unverified`; each was recomputed from the raw client rows (`artifacts/client-rows.jsonl`) and aider result files by the author of the folder, which is a cross-check and not verification.

- **Single stream, 12k prompt, cold (3 runs):** first token 9.27 s (range 9.19 to 10.82 s), decode 20.1 t/s (range 19.99 to 20.09 t/s) (`results.jsonl:1`).
- **Single stream, warm (3 runs):** first token 1.56 s, decode 19.7 t/s, 11040 prompt tokens reused of about 12066 (`results.jsonl:2`).
- **Four streams, cold:** aggregate 23.2 t/s, 10.7 t/s per stream, first-token median 30.8 s (range 15.4 to 39.9 s) (`results.jsonl:3`).
- **Four streams, warm:** aggregate 46.0 t/s (by seed 46.02, 46.82 and 45.78), 13.6 t/s per stream, first-token median 4.87 s (`results.jsonl:4`).
- **Aider, 60 exercises:** 40 passed within two tries (66.7 percent), 18 on the first try, 1 malformed response, 2 error outputs, 104 user asks, 6422 s wall time, 412.9 s per case; the aider container exited 0 (`results.jsonl:5`, `artifacts/aider-stats.txt:7-10,12-15,27`).
- **Health:** no crash was observed, with limits. The last sampler reading shows `/health` 200 and a resident set of 8.90 GiB at 7418 s after launch; the kernel log held one `svm_range_restore_work` workqueue warning since launch; the throttle field read THROTTLED in 8 of 100 per-GPU readings, unanalysed (`artifacts/health-thermal.txt:4,7,11`). The sampler stopped at that reading, so the evidence ends there.
- **Launch invariants:** `HSA_ENABLE_SDMA=0`, two GPUs visible, 4 slots of 49152 tokens, clean source tree, core pattern set and core-file size limit unlimited; model files not re-hashed (`artifacts/invariants.txt:1-3,9-15`). No core file evidence beyond that is held in this folder.

## Timeline (UTC)

Start times of cells are the `run_id` timestamps; the aider end time is derived (start plus wall seconds). Times marked derived are not logged directly.

| Time | Event | Source |
|---|---|---|
| 2026-11-10 05:26:45 | Server launched | `artifacts/server-note.txt:1` (epoch 1794288405) |
| 2026-11-10 05:27:38 | `single12k_cold` starts | `results.jsonl:1` |
| 2026-11-10 05:29:44 | `single12k_warm` starts | `results.jsonl:2` |
| 2026-11-10 05:32:27 | `x4_cold` starts | `results.jsonl:3` |
| 2026-11-10 05:36:34 | `x4_warm` starts | `results.jsonl:4` |
| 2026-11-10 05:40:47 | Aider run starts | `results.jsonl:5` |
| 2026-11-10 07:27:49 | Aider run ends (derived: 05:40:47 plus 6422 s) | `results.jsonl:5` |
| 2026-11-10 07:30:23 | Last sampler reading, `/health` 200 | `artifacts/health-thermal.txt:4` |
| 2026-11-10 07:30:30 | OpenCode not-run note written; server stopped by recorded process id | `artifacts/opencode-status.txt:1` |

## Sources

All files are in this run folder. Figures: `results.jsonl` lines 1 to 6; `artifacts/aider-stats.txt`; `artifacts/health-thermal.txt`; `artifacts/invariants.txt`; `artifacts/server-note.txt`; `artifacts/cmdline.txt`; `artifacts/opencode-status.txt`. The 3 h 42 min 45 s gap comes from `../../procedure.md`; the earlier-run description comes from `../../../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/run.md`. Cell end times other than aider's are not recorded and are not given.
