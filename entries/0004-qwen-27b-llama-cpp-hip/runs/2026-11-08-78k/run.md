---
status: unverified
---

# Single stream at 78k tokens on the second GPU

## Purpose

Prefill and decode rates of the plain configuration at a cold prompt of about 77500 tokens, on the second card (GPU1), one slot, with the pinned build.

## Differences from procedure

- Not a method cell: the method defines 12000-token prompts. The cell is named `single78k_cold` in `results.jsonl`.
- Context is 98304 tokens in one slot (`-c 98304 -np 1`, `artifacts/cmdline.txt`); the method compares 4 slots of 49152 tokens. Apart from `-c`, the launch line equals that of `../2026-11-07-single-stream-plain/` (`artifacts/cmdline.txt` against that run's `artifacts/cmdline.txt`).
- The prompts held 77501 to 77504 tokens by the server's count. The client sizes the request body from a tokenizer estimate (77441 tokens), not to 78000 (`artifacts/bench-rows.jsonl`, `artifacts/bench-seed-output.txt`).
- Each of the three requests is a separate client call with one run (`--runs 1`, seeds 0, 1 and 2; `artifacts/bench-commands.txt`), with `--no-think`.
- The server's device environment is not captured in the run folder; the launching wrapper selects the card by device id (see `environment.md`).
- Whether the large model download that ran during the preceding cells was still running during this run is not recorded (`artifacts/report-excerpts.txt` states a concurrent download for the preceding cells only).

## Outcome

Failures and gaps first: no cell failed and no cell was skipped. The only cell is `single78k_cold`; all three requests returned status `ok`, exit code 0 (`artifacts/timestamps.txt`) and finished with `stop` (570, 438 and 432 tokens), with no reasoning chunks. All invariant checks passed (13 PASS lines, no FAIL, `artifacts/invariants.txt`).

Measurements (`unverified`; `results.jsonl`):

- Prefill: median 310.7 t/s (310.6 to 311.2), over 77.5k tokens.
- First-token time: median 250.2 s (249.3 to 250.5).
- Decode: median 16.03 t/s (16.01 to 16.03).
- For comparison, the same configuration at 12k tokens decodes at 19.35 t/s and prefills at 431.8 t/s on the same card (`../2026-11-07-single-stream-plain/results.jsonl`); different server instance, different day.

Thermal behaviour: GPU1 was reported THROTTLED in 40 of 48 monitor snapshots, at 240 to 251 W socket power; the summary report gives a junction peak of 77 C and a 250 W power cap (`artifacts/thermal.log`, `artifacts/report-excerpts.txt`). Decode rates of the three requests agree to within 0.2 percent, so no drift is visible across them. The meaning of the throttle flag, and its effect on prefill, were not analysed.

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 01:02:39 | Server launched | `artifacts/timestamps.txt` |
| 01:02:46 | Health 200, about 10 s after launch | `artifacts/timestamps.txt` |
| 01:02:57 to 01:07:42 | Request 1 (seed 0) | `artifacts/bench-rows.jsonl` |
| 01:08:04 to 01:12:42 | Request 2 (seed 1) | `artifacts/bench-rows.jsonl` |
| 01:12:53 to 01:17:31 | Request 3 (seed 2) | `artifacts/bench-rows.jsonl` |
| 01:17:42 | Server gone; VRAM back to 16 MB on both cards | `artifacts/timestamps.txt` |

The previous server start on this machine was at 00:47:34 and the next at 01:18:03 (`artifacts/report-excerpts.txt`).

## Sources

Files in `artifacts/` were copied from the run's raw files and scrubbed as described in `../2026-11-07-single-stream-plain/run.md`, "Sources". `start_server.sh` is a parameterised reconstruction of the launch line, not the as-run wrapper.
