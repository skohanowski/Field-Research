---
status: unverified
---

# Matrix run: llama.cpp HIP, embedding table in host RAM

Run status is `unverified`: five cells were measured and none was independently checked; one cell (`opencode_probes`) is `not-run`.

## Purpose

First of four configurations measured in the Qwen3.8-Flash-Next IQ3_XXS backend matrix on two V620 GPUs. The run measures the llama.cpp HIP server with `--lazy-mode off` and the per-layer token embedding table forced into host RAM (`-ot per_layer_token_embd=CPU`), over the protocol's cells: single stream (cold and warm), four streams (cold and warm), the 60-exercise aider subset and the OpenCode probe set.

## Differences from procedure

- `single12k_warm` has two measured runs (seeds 1 and 2; seed 0 is the primer) instead of three. The client command list holds seeds 0 to 2 only (`artifacts/bench-commands.txt:5-7`).
- `opencode_probes` was not run. No note documents it; the probe directory was found empty, so the omission is inferred and the reason is unknown (`artifacts/opencode-status.txt:1`).
- Only the first configuration of the sequence, so no start-to-start cool-down gap applies (`../../procedure.md`).
- The launcher in `artifacts/` is a parameterised copy, not the as-run script. The recorded command line is `artifacts/cmdline.txt:1`.
- The benchmark client, thermal publisher and guard script are not in the folder, so the cells cannot be repeated from this folder alone.

## Outcome

Not run: the OpenCode probes (`results.jsonl:6`). No cell was aborted. Every measured figure is `unverified`; each was recomputed from the raw client rows (`artifacts/client-rows.jsonl`) and aider result files by the author of the folder, which is a cross-check and not verification.

- **Single stream, 12k prompt, cold (3 runs):** first token 9.12 s (range 9.11 to 9.20 s), decode 20.1 t/s (range 19.99 to 20.24 t/s) (`results.jsonl:1`).
- **Single stream, warm (2 runs):** first token 1.57 s, decode 19.9 t/s, 11040 prompt tokens reused of about 12066 (`results.jsonl:2`).
- **Four streams, cold:** aggregate 23.3 t/s, 11.3 t/s per stream, first-token median 32.2 s (range 15.5 to 40.2 s) (`results.jsonl:3`).
- **Four streams, warm:** aggregate 46.7 t/s (by seed 46.96, 45.63 and 46.75), 14.0 t/s per stream, first-token median 4.85 s (`results.jsonl:4`).
- **Aider, 60 exercises:** 41 passed within two tries (68.3 percent), 22 on the first try, 0 malformed responses, 111 user asks, 7423 s wall time, 446.2 s per case; the aider container exited 0 (`results.jsonl:5`, `artifacts/aider-stats.txt:8-10,13,15,27`).
- **Health:** no crash was observed, with limits. The last sampler reading shows `/health` 200 and a resident set of 30721 MiB (30.0 GiB) at 8263 s after launch; the kernel log held two `svm_range_restore_work` workqueue warnings since launch; the throttle field read THROTTLED in 9 of 82 per-GPU readings, unanalysed (`artifacts/health-thermal.txt:4,7-8,12`). The sampler stopped at that reading, so the evidence ends there.
- **Launch invariants:** two GPUs visible, 4 slots of 49152 tokens, alias `local-flash-next-iq3`, binary sha256 and clean source tree recorded, model files not re-hashed (`artifacts/invariants.txt:1-3,9,14-15`).

## Timeline (UTC, 2026-11-09)

Start times of cells are the `run_id` timestamps; the aider end time is derived (start plus wall seconds). Times marked derived are not logged directly.

| Time | Event | Source |
|---|---|---|
| 21:26:03 | OpenCode probe directory created (empty) | `artifacts/opencode-status.txt:1` |
| 21:26:04 | Server launched | `artifacts/server-note.txt:1` (epoch 1794259564) |
| 21:27:47 | `single12k_cold` starts | `results.jsonl:1` |
| 21:29:54 | `single12k_warm` starts | `results.jsonl:2` |
| 21:31:22 | `x4_cold` starts | `results.jsonl:3` |
| 21:35:31 | `x4_warm` starts | `results.jsonl:4` |
| 21:39:33 | Aider run starts | `results.jsonl:5` |
| 23:43:16 | Aider run ends (derived: 21:39:33 plus 7423 s) | `results.jsonl:5` |
| 23:43:46 | Last sampler reading, `/health` 200 | `artifacts/health-thermal.txt:4` |

## Sources

All files are in this run folder. Figures: `results.jsonl` lines 1 to 6; `artifacts/aider-stats.txt`; `artifacts/health-thermal.txt`; `artifacts/invariants.txt`; `artifacts/server-note.txt`; `artifacts/cmdline.txt`; `artifacts/bench-commands.txt`; `artifacts/opencode-status.txt`. Cell end times other than aider's, and the server stop time, are not recorded and are not given.
