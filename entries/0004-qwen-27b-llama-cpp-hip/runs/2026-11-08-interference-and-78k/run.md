---
status: unverified
---

# Interference of two 40k prompts, and 78k single stream

Run status is `unverified`: five cells were measured (four overlap cells, one 78k cell) and none was checked independently.

## Purpose

How much a stream that is decoding is slowed by a second 40k-token prompt prefilling in the same server (cells I1 to I4, two slots), for 2 and 3 drafts and for the default and a large batch setting; and the decode rate of a 77.5k-token prompt with one slot (cell L2). The card is the one at bus address 0000:02:00.0.

## Differences from procedure

- **Local cells.** `interference_2x40k_cold` and `single78k_cold` are not cells of the method.
- **Two seeds per overlap cell, one call per seed.** Each seed is a separate client call of one run with a different prompt pair; the calls were kept to one run each so that each fitted the foreground time limit of the wrapper (the original report gives the 600 s cap as the reason, `artifacts/source-report-excerpts.txt`, `REPORT.md:39`).
- **Flags changed from run 1:** `-np 2` and `-cram 0` for I1 to I4, `-c 98304` for L2 (`procedure.md`). I1 and I2 use `--spec-draft-n-max 2`.
- **No `--no-think`** in the overlap calls; a warm-up request without chat-template arguments returned no reasoning content, and every row has zero reasoning chunks (`REPORT.md:40` in the excerpts).
- **Concurrent activity.** The report records a download of about 84 GB to the model disk during the four overlap cells (`REPORT.md:3` in `artifacts/source-report-excerpts.txt`). The model was resident in GPU memory and the servers became healthy in about 10 s.
- The launcher in `artifacts/launch.sh` is a parameterised copy; recorded command lines are `artifacts/<cell>/cmdline.txt`. The benchmark client, wrappers and prompt corpus are not in the folder.

## Outcome

No cell failed. Every figure is `unverified`; per-row values were recomputed from the saved client rows by the author of the folder (`artifacts/interference-rows.tsv`, `artifacts/derive_stats.py`).

- **Overlap cells (stream 1 decodes while stream 2 prefills):** stream-1 decode rate inside the overlap window, seed 0 and seed 1 (`results.jsonl:1-4`):

| Cell | Drafts | Batch flags | Window decode t/s | Window length s | Whole-stream decode t/s | Stream-1 acceptance |
|---|---|---|---|---|---|---|
| I1 | 2 | default | 0.32, 0.28 | 164.7, 189.0 | 2.73, 2.43 | 0.670, 0.696 |
| I2 | 2 | `-b 4096 -ub 1024` | 0.18, 0.22 | 160.0, 131.9 | 2.77, 3.25 | 0.675, 0.662 |
| I3 | 3 | default | 0.38, 0.33 | 165.2, 189.5 | 2.87, 2.44 | 0.566, 0.582 |
| I4 | 3 | `-b 4096 -ub 1024` | 0.24, 0.27 | 160.1, 132.1 | 2.80, 3.28 | 0.590, 0.585 |

- Coverage of every window is 1.0. Stream 1 emits about 29 to 63 tokens inside a window. Stream 2 decodes at 14.8 to 16.1 t/s after its first token, which comes after 131.9 to 189.5 s. All 16 rows ended on a natural stop with 393 to 562 completion tokens, below the 1500-token limit.
- **Prefill of stream 1:** 357.4 to 362.7 t/s in seed 0 of every cell; in seed 1 215.5 (I1) and 217.5 (I3) with the default batch, and 253.1 (I2) and 254.4 (I4) with `-b 4096 -ub 1024`. Cause not determined. The source report offers an untested guess (KV retained for the idle slot in the shared pool) (`REPORT.md:22` in the excerpts).
- **78k single stream (L2, `results.jsonl:5`):** decode 22.89 t/s median (22.71 to 26.49), prefill 302.9 t/s, first token after 256.69 s (256.03 to 256.78), acceptance 0.564 median (0.558 to 0.707); prompts of 77501 to 77504 tokens. Seed 0 ended at the 600-token limit (`finish_reason` length) with acceptance 0.707 and the highest decode rate; seeds 1 and 2 stopped at 421 and 544 tokens.
- **Launch invariants:** 13 of 13 pass in every server (`artifacts/<cell>/invariants.txt`). GPU memory on the selected card after load: 25850 MB in I1 (the other cells are in their invariants files); 16 MB on the other card.
- **Throttling:** the amd-smi readings of the loaded card read THROTTLED in 34 of 41 (I1), 31 of 37 (I2), 34 of 41 (I3), 29 of 35 (I4) and 39 of 47 (L2) readings, with socket power 161 to 252 W in those readings; junction temperature at most 77 C (78 C in one hwmon reading of L2), memory temperature 70 C according to the original report (`REPORT.md:47` in the excerpts). The original report states a 250 W power cap; no file in this folder records the cap. The effect on throughput was not analysed.
- **Kernel log:** not saved for this run. The original report lists no incident.

## Timeline (UTC)

Cell start is the first client request (the `run_id` timestamp); servers were launched about 10 to 20 s earlier.

| Time | Event | Source |
|---|---|---|
| 2026-11-07 23:47:11 | Previous server start (cell D of the first run, a different speculative setting) | `runs/2026-11-07-single-stream-mtp/artifacts/cellD-ngram-mod/times.txt` |
| 2026-11-08 00:02:16 | I1 server launched (15 min 05 s later); healthy 00:02:23; first request 00:02:43; server gone 00:15:37 | `artifacts/I1_n2_ub512/times.txt` |
| 00:17:22 | I2 launched; first request 00:17:36; gone 00:28:55 | `artifacts/I2_n2_b4096_ub1024/times.txt` |
| 00:32:28 | I3 launched; first request 00:32:41; gone 00:45:21 | `artifacts/I3_n3_ub512/times.txt` |
| 00:47:34 | I4 launched; first request 00:47:48; gone 00:58:25 | `artifacts/I4_n3_b4096_ub1024/times.txt` |
| 01:02:39 | Server of a different configuration (same model, no speculation) | `artifacts/source-report-excerpts.txt` (`REPORT.md:47`) |
| 01:18:03 | L2 launched; healthy 01:18:10; first request 01:18:17; gone 01:32:46 | `artifacts/L2_mtp_n3_b4096_ub1024_78k/times.txt` |

Consecutive launches are 15 min 05 s to 15 min 24 s apart.

## Sources

All files are in this run folder. Figures: `results.jsonl`; `artifacts/<cell>/` for I1 to I4 and L2 (`bench.jsonl` client rows, `bench_cmds.txt`, `bench_rc.txt`, `cmdline.txt`, `invariants.txt`, `server.log`, `thermal.log`, `guard_*.txt`, `times.txt`, `corpus_sha.txt`); `artifacts/interference-rows.tsv`; `artifacts/build-and-model.txt`; `artifacts/source-report-excerpts.txt`. `artifacts/launch.sh` and `artifacts/derive_stats.py` are tools written for this folder. The source folder of this run held no analysis file for the overlap cells; their per-row table was derived from the client rows. In the copied `server.log` files the leading elapsed-time stamp `m.ss.mmm.uuu` is written `m:ss.mmm.uuu` so that it is not read as an address; nothing else in the logs was changed except paths.
