---
status: unverified
---

# Matrix run: llama.cpp Vulkan (RADV)

Run status is `unverified`: five cells were measured and none was independently checked; one cell (`opencode_probes`) is `not-run`.

## Purpose

Second of four configurations measured in the Qwen3.8-Flash-Next IQ3_XXS backend matrix on two V620 GPUs. The run measures the llama.cpp Vulkan server (Mesa RADV, devices `Vulkan0` and `Vulkan1`, `--lazy-mode on`) over the protocol's cells: single stream (cold and warm), four streams (cold and warm), the 60-exercise aider subset and the OpenCode probe set.

## Differences from procedure

- `opencode_probes` was not run. No note documents it; the probe directory was found empty, so the omission is inferred and the reason is unknown (`artifacts/opencode-status.txt:1`).
- No core-file setting is recorded for this arm: the launch record holds neither the kernel core pattern nor the core-file size limit (`artifacts/invariants.txt`), so a missing core file would not exclude a crash.
- This arm mounted its own copy of the aider settings file, a multi-entry file; only the entry for this alias is kept in `artifacts/aider-model-settings.yml`.
- Start-to-start gap before this launch: 2 h 18 min 52 s after the first server start (`../../procedure.md`).
- The launcher in `artifacts/` is a parameterised copy, not the as-run script. The recorded command line is `artifacts/cmdline.txt:1`; the as-run launcher is named in `artifacts/server-note.txt:6`, and its path is not reproduced here.
- The benchmark client, thermal publisher and guard script are not in the folder, so the cells cannot be repeated from this folder alone.

## Outcome

Not run: the OpenCode probes (`results.jsonl:6`). No cell was aborted. Every measured figure is `unverified`; each was recomputed from the raw client rows (`artifacts/client-rows.jsonl`) and aider result files by the author of the folder, which is a cross-check and not verification.

- **Single stream, 12k prompt, cold (3 runs):** first token 14.86 s (range 14.66 to 17.36 s), decode 31.9 t/s (range 31.90 to 32.65 t/s) (`results.jsonl:1`).
- **Single stream, warm (3 runs):** first token 2.19 s, decode 31.4 t/s, 11040 prompt tokens reused of about 12066 (`results.jsonl:2`).
- **Four streams, cold:** aggregate 17.4 t/s (by seed 18.29, 17.34 and 17.44), 11.3 t/s per stream, first-token median 50.5 s (range 24.4 to 66.5 s). The aggregate is far below the warm cell's because four 12k prefills dominate the call (`results.jsonl:3`).
- **Four streams, warm:** aggregate 50.6 t/s (by seed 49.78, 50.89 and 50.59), 17.5 t/s per stream, first-token median 7.91 s (`results.jsonl:4`).
- **Aider, 60 exercises:** 43 passed within two tries (71.7 percent), 23 on the first try, 2 malformed responses, 2 error outputs, 84 user asks, 5373 s wall time, 342.5 s per case; the aider container exited 0 (`results.jsonl:5`, `artifacts/aider-stats.txt:9-10,12-15,27`).
- **Health:** no crash was observed, with limits. The last sampler reading shows `/health` 200 and a resident set of 7.08 GiB at 7087 s after launch; the kernel log held three `amdgpu_gfx_profile_idle_work_handler` workqueue warnings since launch; the throttle field read THROTTLED in 13 of 102 per-GPU readings, unanalysed (`artifacts/health-thermal.txt:4,7-9,13`). The sampler stopped at that reading, so the evidence ends there.
- **Launch invariants:** two V620 RADV devices listed, no CPU renderer, 4 slots of 49152 tokens, alias `local-flash-next-iq3-vulkan`, clean source tree, model files not re-hashed (`artifacts/invariants.txt:1-3,9,11-16`).

## Timeline (UTC)

Start times of cells are the `run_id` timestamps; the aider end time is derived (start plus wall seconds). Times marked derived are not logged directly.

| Time | Event | Source |
|---|---|---|
| 2026-11-09 23:44:56 | Server launched | `artifacts/server-note.txt:4` (epoch 1794267896) |
| 2026-11-09 23:46:04 | OpenCode probe directory created (empty) | `artifacts/opencode-status.txt:1` |
| 2026-11-09 23:47:23 | `single12k_cold` starts | `results.jsonl:1` |
| 2026-11-09 23:49:33 | `single12k_warm` starts | `results.jsonl:2` |
| 2026-11-09 23:56:24 | `x4_cold` starts | `results.jsonl:3` |
| 2026-11-10 00:01:27 | `x4_warm` starts | `results.jsonl:4` |
| 2026-11-10 00:10:24 | Aider run starts | `results.jsonl:5` |
| 2026-11-10 01:39:57 | Aider run ends (derived: 00:10:24 plus 5373 s) | `results.jsonl:5` |
| 2026-11-10 01:43:03 | Last sampler reading, `/health` 200 | `artifacts/health-thermal.txt:4` |

## Sources

All files are in this run folder. Figures: `results.jsonl` lines 1 to 6; `artifacts/aider-stats.txt`; `artifacts/health-thermal.txt`; `artifacts/invariants.txt`; `artifacts/server-note.txt`; `artifacts/cmdline.txt`; `artifacts/opencode-status.txt`. Cell end times other than aider's, and the server stop time, are not recorded and are not given. `../../procedure.md` records the 2 h 18 min 52 s gap, which this folder's artifacts do not contain on their own.
