---
status: unverified
---

# Single stream, 12k prompt, MTP with default and large batch

Run status is `unverified`: two cells were measured and neither was checked independently; five cells of the method were not run.

## Purpose

Decode and prefill rate of the configuration with one slot and a cold 12k-token prompt, on the card at bus address 0000:02:00.0, with the default batch size (cell B) and with `-b 4096 -ub 1024` (cell C). Both servers use three drafts per step.

## Differences from procedure

- **Not run:** `single12k_warm`, `x4_cold`, `x4_warm`, the aider subset and the OpenCode probes. No data exists for them and `results.jsonl` has no rows for them. Concurrency above one stream was not part of this run.
- **Cell D (a different speculative setting).** A third server (launched 23:47:11) ran with `--spec-type ngram-mod,draft-mtp`. The source folder marks its flag set as inferred, not recorded. Its three rows are `results.jsonl:3` and the raw records are in `artifacts/cellD-ngram-mod/`. The source report states the cell is run-order dependent (decode 34.75, 41.08 and 130.49 t/s in order, draft acceptance 0.601, 0.604 and 0.864) and that its median must not be read as a gain; the cause was not confirmed.
- The launcher in `artifacts/launch.sh` is a parameterised copy. The recorded command lines are `artifacts/B_mtp_n3/cmdline.txt` and `artifacts/C_mtp_n3_b4096_ub1024/cmdline.txt`.
- Output limit 600 tokens, one slot, server temperature 0.2 with requests at 0 (see `procedure.md`).
- The benchmark client, wrappers, prompt corpus and thermal publisher are not in the folder.

## Outcome

No cell failed. Five cells of the method were not run (above). Every measured figure is `unverified`; each was recomputed from the saved client rows by the author of the folder with `artifacts/derive_stats.py`, which is a cross-check, not verification.

- **Cell B (default batch), 3 cold rows:** decode 34.58 t/s (33.93 to 34.69), prefill 417.7 t/s (416.5 to 421.9), first token 29.07 s (28.68 to 29.16), acceptance 0.600 (0.583 to 0.601) (`results.jsonl:1`).
- **Cell C (`-b 4096 -ub 1024`), 3 cold rows:** decode 34.53 t/s (33.97 to 34.72), prefill 423.8 t/s (422.5 to 427.8), first token 28.66 s (28.29 to 28.74), acceptance 0.600 (0.583 to 0.601) (`results.jsonl:2`).
- The two cells use the same three prompts (equal prompt hashes in both `bench.jsonl` files) and produce the same completion lengths (517, 488 and 529 tokens) and draft counts (552, 522 and 576 drafted).
- **Launch invariants:** 13 of 13 checks pass in both servers (`artifacts/*/invariants.txt`): process image is the pinned binary, source tree clean, one ROCm device in the log, GPU memory rises on the selected card only (25553 MB in B, 26103 MB in C, 16 MB on the other card), corpus checksum matches, thermal publisher ok.
- **Thermals:** junction temperature at most 58 C (B) and 57 C (C) on the loaded card in the hwmon readings (63 and 64 C in the publisher readings), socket power at most 218 W (publisher reading), 0 of 16 amd-smi readings per cell reported THROTTLED (`artifacts/*/thermal.log`). Guard margins printed 44.0 to 70.0 C (`guard_*.txt`).
- **Kernel log before the run:** 3276 lines of `amdgpu: SVM mapping failed, exceeds resident system memory limit`, last stamped 22:33:25, 43 minutes before the first cell of this run (`artifacts/kernel-log-precheck.txt`). The count and stamps match the dump of the Q3_K_XL `--n-cpu-moe 8` start of another model, whose load window (22:22:00 to about 22:33:30) contains them ([entry 0002, run 2026-11-07-cold-12k](../../../0002-flash-next-cpu-moe-offload/runs/2026-11-07-cold-12k/run.md)); they did not come from the earlier load stall ([entry 0003](../../../0003-flash-next-mmap-load-stall/)), which the original report names as their source. The lines predate this run's server. No kernel log was saved during the cells.
- The last snapshot of each `thermal.log`, taken after the server was stopped, shows 16 MB of memory in use on both cards.

## Timeline (UTC, 2026-11-07)

| Time | Event | Source |
|---|---|---|
| 22:46 | Pre-run kernel-log and device check; llama-bench call on the same build (no result row) | `artifacts/kernel-log-precheck.txt`, `artifacts/device-lines.txt` |
| 23:01:47 | Previous server start (a different configuration, same model, no speculation) | `artifacts/source-report-excerpts.txt` (`REPORT.md:13`) |
| 23:17:00 | Cell B server launched; healthy 23:17:07 | `artifacts/B_mtp_n3/times.txt` |
| 23:17:15 | First request of B (seed 0) | `results.jsonl:1` (run id) |
| 23:19:28 | B server gone | `artifacts/B_mtp_n3/times.txt` |
| 23:32:05 | Cell C server launched (15 min 05 s after B); healthy 23:32:12 | `artifacts/C_mtp_n3_b4096_ub1024/times.txt` |
| 23:32:22 | First request of C (seed 0) | `results.jsonl:2` (run id) |
| 23:34:35 | C server gone | same file |
| 23:47:11 | Cell D server launched (excluded) | `artifacts/cellD-ngram-mod/times.txt` |
| 23:49:23 | D server gone | same file |

## Sources

All files are in this run folder. Figures: `results.jsonl`; `artifacts/B_mtp_n3/` and `artifacts/C_mtp_n3_b4096_ub1024/` (`bench.jsonl` client rows, `analysis.txt` source analysis, `cmdline.txt`, `invariants.txt`, `server.log`, `thermal.log`, `guard_*.txt`, `times.txt`, `corpus_sha.txt`); `artifacts/cellD-ngram-mod/`; `artifacts/build-and-model.txt`; `artifacts/device-lines.txt`; `artifacts/build-log-excerpt.txt`; `artifacts/kernel-log-precheck.txt`; `artifacts/source-report-excerpts.txt` (statements not held elsewhere). `artifacts/launch.sh` and `artifacts/derive_stats.py` are tools written for this folder. Sizes of the copied logs are small (largest 48 KB); nothing was shortened. In the copied `server.log` files the leading elapsed-time stamp `m.ss.mmm.uuu` is written `m:ss.mmm.uuu` so that it is not read as an address; nothing else in the logs was changed except paths.
