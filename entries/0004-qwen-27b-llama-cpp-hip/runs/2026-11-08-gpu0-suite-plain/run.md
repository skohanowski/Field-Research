---
status: unverified
---

# Single-stream, three-stream and overlap suite on the first GPU

## Purpose

The plain configuration on the first card (GPU0) with three slots: single-stream 12k, three simultaneous 12k streams cold and warm, and a 40k-token prefill overlapping a decoding stream. The suite is the plain-decode member of a pair of suites run on this card; the other member is a different configuration and belongs to another exploration.

## Differences from procedure

- Card: GPU0 (PCI 01:00.0). The first two runs used GPU1.
- Slots and context: three slots on a unified KV pool, `-c 294912 -np 3`. The server clamps the per-slot context to the model's training context, 262144 tokens (`artifacts/server.log:20,30`, `artifacts/invariants-transcript.txt`). The method compares 4 slots of 49152 tokens.
- Cache and checkpoint flags differ from the first two runs: `--ctx-checkpoints 4 -cram 8192` against `8` and `16384`; no `--slot-prompt-similarity`; `--presence-penalty 0.0 --frequency-penalty 0.0` added; `--spec-draft-n-max 4` against `3` (inert with `--spec-type none`). The launch line was read from the source launcher at launch time and the launch aborted if its shape differed (`artifacts/launcher-template.txt`). These flags set host-side cache sizes and sampling penalties; model, projector, offload, KV types and speculative setting are the same as in the first two runs.
- Output limit 400 tokens in the 12k cells, not 600; 1500 in the 40k cell. Warm cell: two measured runs, not three.
- Cells `x3_cold`, `x3_warm` and `interference_2x40k_cold` are not method cells.
- The bench client's command lines were not saved; the parameters are read from the rows (`artifacts/S1-rows.jsonl` to `artifacts/S4-rows.jsonl`). The suite log shows each call's output (`artifacts/suite.log`).
- Reasoning is off by server flags; every row has zero reasoning chunks.

## Outcome

Failures and gaps first.

- **Invariants record overwritten.** After the server was stopped, the invariant check was run again by mistake and overwrote the run's `invariants.txt`, `props.json` and the server-environment record. What remains: a copy of the output seen while the server was live, with one expectation (the per-slot context) edited after a first FAIL (`artifacts/invariants-transcript.txt`, 14 PASS lines, no FAIL); `props.json` restored from the end-of-suite copy; the server environment restored from the same transcript (`artifacts/server-env.txt`); and the overwriting output itself (`artifacts/invariants-overwritten.txt`). That output has 4 FAIL lines caused by the stopped server, and its `n_ctx` (196608) and VRAM (27297 MB) match the settings that the summary report gives for the server that followed (`-c 196608`), not this suite. It is kept as evidence of the overwrite and carries no weight. The invariants of this suite are therefore transcript-grade only.
- No cell failed and none was skipped. All 20 rows have status `ok` and zero reasoning chunks; no row-level flag was raised (`artifacts/analysis.txt`).
- Many rows end at the output limit (`finish_reason` length): 3 of 3 in `single12k_cold`, 6 of 6 in `x3_cold`, 6 of 9 in the warm cell including the primer run. Decode rates are then over exactly 400 tokens.
- The `overlap_decode_tps` field of the warm-cell rows is not a decode rate (1872.5 and 8.8 t/s in `artifacts/suite.log`) and is not used.

Measurements (all `unverified`; `results.jsonl`):

- `single12k_cold`: decode 19.38, 18.70 and 18.08 t/s in request order (median 18.70); first-token time 27.4, 31.6 and 35.8 s; prefill 441.2, 382.7 and 337.8 t/s. Rates fall from request to request; the cause is not established by the copied files.
- `x3_cold` (three simultaneous 12k prompts): aggregate 8.43 t/s over two runs (8.46, 8.40); per-stream decode median 7.62 t/s (4.48 to 13.50) because the three streams did not start decoding together (cause not examined); first-token times 52 to 113 s.
- `x3_warm` (primer excluded, two measured runs): aggregate 33.37 t/s (32.92, 33.81); per-stream decode median 13.41 t/s (13.33 to 13.75); first-token time median 5.50 s; 11552 to 11557 prompt tokens reused per row.
- `interference_2x40k_cold`: while a second 40k prompt prefilled for 170.4 s, the first stream decoded at 0.14 t/s (24 tokens in the window); the second stream's first token came after 170.4 s and it then decoded at 14.14 t/s. One run.

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 02:56:02 | Server launched | `artifacts/timestamps.txt` |
| 02:56:24 | Health 200, about 25 s after launch | `artifacts/timestamps.txt` |
| 02:56:52 to 02:59:31 | `single12k_cold` | `artifacts/suite.log` |
| 02:59:31 to 03:04:16 | `x3_cold` | `artifacts/suite.log` |
| 03:04:16 to 03:07:48 | `x3_warm` (primer 03:04:16 to 03:06:38) | `artifacts/suite.log`, `artifacts/S3-rows.jsonl` |
| 03:07:49 to 03:13:34 | `interference_2x40k_cold` | `artifacts/suite.log` |
| 03:13:44 | Suite end | `artifacts/timestamps.txt` |
| 03:13:45 | Server gone; VRAM back to 16 MB on both cards | `artifacts/timestamps.txt` |

Before this suite, five Flash-Next IQ3_XXS servers ran on both cards between 01:37:23 and 02:50:48 (start times 01:37:23, 01:52:31, 02:07:41, 02:22:46 and 02:38:34; the last stopped 02:50:48, 5 min 14 s before this suite launched at 02:56:02), so the first card and the page cache were in use right before the measurements ([entry 0002, run 2026-11-08-three-suites](../../../0002-flash-next-cpu-moe-offload/runs/2026-11-08-three-suites/run.md)). The previous server start of the earlier 27B runs was at 01:18:03 (`../2026-11-08-78k/artifacts/report-excerpts.txt`).

## Sources

Files in `artifacts/` were copied from the run's raw files and scrubbed as described in `../2026-11-07-single-stream-plain/run.md`, "Sources". The temperature logs of the suite (`gpu0temps_*`, columns unlabelled) and the memory-statistics logs are not copied. `start_server.sh` is a parameterised reconstruction of the launch line, not the as-run wrapper.
