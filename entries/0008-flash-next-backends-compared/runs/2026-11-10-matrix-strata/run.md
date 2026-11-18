---
status: aborted
---

# Matrix run: Strata engine

Run status is `aborted`. The aider cell was stopped by the operator with 7 of 60 exercises finished and reports no score. The OpenCode probes were not run. The four timed cells finished but are `unverified`, and both warm cells failed their warm condition (no cache reuse).

## Purpose

Third of four configurations measured in the Qwen3.8-Flash-Next IQ3_XXS backend matrix on two V620 GPUs. The run measures the Strata HIP engine (version 0.1.59.1) serving the same GGUF shards as the llama.cpp runs, with automatic layer split, int8 KV cache, speculative drafting (`--spec 4`), automatic expert cache and the embedding table read into RAM. It covers the protocol's cells: single stream (cold and warm), four streams (cold and warm), the 60-exercise aider subset and the OpenCode probe set.

## Differences from procedure

- **Aider reasoning:** the server had reasoning enabled during the aider cell (thinking budget about 35000 tokens in its progress lines), while the timed cells used the client flag `--no-think` and the llama.cpp runs used reasoning off. The comparability rule on reasoning is not met (`artifacts/aider-aborted.txt:8`).
- **Warm cells:** `cache_n` was 0 on every measured row of both warm cells, so they measure cold prefills; the warm comparability rule is not met (`results.jsonl:2,4`).
- **Prompt sizing:** prompts were sized with `--tokens-per-char 0.2565` instead of the server tokenizer, giving 12001 to 12012 prompt tokens (`artifacts/bench-commands.txt:2-15`, `results.jsonl:1`).
- **Engine settings:** int8 KV cache, `--spec 4`, expert cache auto, `--ple-io ram`, two batch groups of two slots, 49152 maximum context (`artifacts/server-note.txt:6`, `../../procedure.md`). The Strata source commit and binary hash are not recorded.
- **Guard at launch:** the as-run launcher did not call the thermal guard; the guard ran before every benchmark seed (`../../procedure.md`).
- **Cool-down:** start-to-start gap before this launch was 1 h 59 min 4 s (`../../procedure.md`).
- **Core files:** the launch record holds no kernel core pattern or core-file size limit.
- The launcher in `artifacts/` is a parameterised copy. The recorded command line is `artifacts/cmdline.txt:1`; the configuration as run is `artifacts/config-as-run.json`. The benchmark client, thermal publisher and guard script are not in the folder.

## Outcome

Failures first:

- **Aider: aborted.** The operator stopped it at 05:23:15Z, 11679 s (3 h 14 min 39 s) after it started, noting a livelock with repeating timeouts. 7 of 60 exercises had a result: 3 passed on the second try, none on the first, 4 failed both tries (`artifacts/aider-aborted.txt:2-5`, `artifacts/aider-per-exercise.tsv`, `results.jsonl:5`). The client log held 19 "provider timed out" messages, the last write 13 min before the abort. The server log recorded 73 completions ended with `cancel=True`, 69 of them at 595 to 605 s (`artifacts/aider-aborted.txt:6-7`). No score is reported and the partial result is not comparable.
- **Warm cells not warm.** Both `single12k_warm` and `x4_warm` reused no cache; the cause was not investigated (`results.jsonl:2,4`).
- **Two failed starts on 2026-11-09, before this run.** Both server processes exited with exit code 2 and a traceback (launched at 20:17:43Z and 20:32:59Z; the exit times are not recorded). The first was started without `--expert-profile` and stopped with "a layer split across GPUs needs --expert-profile". The second added `--expert-profile` and `--expert-cache auto` and stopped because the native pack "needs --native SHARD1, --spec T (T >= 2) and --prefill CHUNK". Neither carried `--spec` or `--prefill`, which the run's command line has, so neither is the configuration of this run; they are published as the start attempts that preceded it (`artifacts/failed-starts-2026-11-09.txt`).
- **OpenCode probes: not run.** A note written 05:26:05Z states the OpenCode client and probe harness were not on the machine that ran the server (`artifacts/opencode-status.txt:1`, `results.jsonl:6`).

Measured cells, all `unverified` (recomputed from the raw client rows by the author of the folder, a cross-check and not verification):

- **Single stream, 12k prompt, cold (3 runs):** first token 23.6 s (range 23.50 to 23.72 s), decode 22.96 t/s (range 22.86 to 23.08 t/s), draft acceptance about 0.106 (`results.jsonl:1`).
- **Single stream, "warm" (3 runs):** first token 23.3 s, decode 22.99 t/s, no cache reuse, draft acceptance about 0.111; a second cold measurement in effect (`results.jsonl:2`).
- **Four streams, cold:** aggregate 14.7 t/s (by seed 14.52, 14.70 and 14.84), 8.4 t/s per stream, first-token median 58.7 s (range 23.3 to 94.3 s); per-stream decode ranges from 4.6 to 27.1 t/s. Draft counts are not recorded for these rows (`results.jsonl:3`).
- **Four streams, "warm":** aggregate 15.0 t/s, 8.6 t/s per stream, first-token median 57.7 s, no cache reuse (`results.jsonl:4`).
- **Search for fatal errors:** none found in the server log (46461 lines), the engine log (1164 lines) or the two 100-line tails. The server log ends with the operator-requested stop. Warnings: 5 replies that reached the token limit while still thinking and 2 that repeated one token. A text search does not detect a silent hang (`artifacts/fatal-error-search.txt:6-16`).
- **Process state at abort:** the wrapper and the engine child were both alive, elapsed 03:39:07; the throttle field read THROTTLED in 10 of 148 per-GPU readings, unanalysed. No sampler log exists for this arm (`artifacts/health-thermal.txt:3-12`).

## Timeline (UTC, 2026-11-10)

Start times of cells are the `run_id` timestamps. The server stop is recorded only through the 05:26:05 note below.

| Time | Event | Source |
|---|---|---|
| 01:44:00 | Server launched | `artifacts/server-note.txt:5` (epoch 1794275040) |
| 01:47:24 | `single12k_cold` starts | `results.jsonl:1` |
| 01:50:04 | `single12k_warm` starts | `results.jsonl:2` |
| 01:53:06 | `x4_cold` starts | `results.jsonl:3` |
| 01:59:15 | `x4_warm` starts | `results.jsonl:4` |
| 02:08:36 | Aider run starts | `artifacts/aider-aborted.txt:4` (epoch 1794276516), `results.jsonl:5` |
| 05:10:04 | Client log last written | `artifacts/aider-aborted.txt:6` |
| 05:23:15 | Aider run aborted by the operator | `artifacts/aider-aborted.txt:2,4` (epoch 1794288195) |
| 05:26:05 | OpenCode not-run note written; server stopped by recorded process id | `artifacts/opencode-status.txt:1` |

## Sources

All files are in this run folder. Figures: `results.jsonl` lines 1 to 6; `artifacts/aider-aborted.txt`; `artifacts/aider-per-exercise.tsv`; `artifacts/fatal-error-search.txt`; `artifacts/health-thermal.txt`; `artifacts/server-note.txt`; `artifacts/cmdline.txt`; `artifacts/bench-commands.txt`; `artifacts/opencode-status.txt`; `artifacts/engine-log-prompt-lines.txt`; `artifacts/failed-starts-2026-11-09.txt`. The cool-down gap and engine settings not listed in the artifacts come from `../../procedure.md`. Cell end times are not recorded and are not given.
