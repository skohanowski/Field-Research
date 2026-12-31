# Run 2026-12-30-hix2-long

Prompts of 61K to 189K tokens, one stream and then four at once, on llama.cpp Vulkan (arm L) and on hix2 (arms V, K, X), one seed per cell.

## Failures and gaps first

- The bar for four long sessions decided before the run (plan file not published) was NOT met. Decision rule R1 (four streams at 96K, median decode of the four at least 5.0 tokens per second on the cold and the warm cell), R2 (four at 128K, arm K) and R2b (four at 189K, arm X) are all DOES NOT MEET, only on the decode bar (C3): median decode of the four streams 2.986 (V) and 2.958 (K) t/s at 96K, 2.880 (K) at 128K and 2.814 (X) at 189K. Every stream of every hix2 four-stream cell ended at exactly 400 tokens with 5 of 5 needles right and no preemption, cancel or HTTP error.
- The 2.8 to 3.0 t/s was measured with `HIX2_QWEN4_MIXED_PREFILL_CHUNK=256` while other prompts were still being read. In the 10 s polls of the four-stream cells, in intervals where one stream decoded and another prefilled, the median was 2.90 decode steps per second (2.80 in X) and 256 prefill tokens per step (recompute_long.py section 4). Steady four-way decode at 96K and up was not measured: at most two streams decoded at once, for at most 4.8 s without a prompt still being read.
- Arm L failed `x4_60_cold` (0 of 4 answered) and answered 0 of 4 on both `x4_96` cells (first tokens reached by 2 of 4 streams, then HTTP 500 `Context size has been exceeded`). At `x4_60` the log shows two slots selected holding 98,670 and 131,458 tokens, the four slot sizes summing to the 262,144-token shared context (98,670 + 131,458 + 30,720 + 1,296 = 262,144) and one failed decode ending all four tasks. At `x4_96` the four prompts total 393,166 tokens. The cause of either failure was not tested.
- Three warm cells are NOT_WARM and their warm figures are withheld: V `single96_warm` (0 of 98,269 prompt tokens reused), V `x4_96_warm` (0, 0, 0, 0) and K `x4_96_warm` (86,016, 0, 0, 0: one stream of four reused its prefix; the cause is not known). In results.jsonl they are `failed` with that reason. The K `x4_96_warm` batch aggregate was 4.14 against 3.15 t/s cold, with one stream of four reusing its prefix.
- One seed per cell and no repeat (a decision before the run; plan file not published). No spread is measured; only large gaps and yes or no outcomes are read. The planned second seeds were switched off before the run and are not in the plan table.
- The quants differ between engines: arm L is UD-IQ3_XXS (77.87 GiB, llama.cpp log `file size`), arms V, K and X are FITQ 3.21 bpw (98.52 GiB file). A speed difference between L and the hix2 arms cannot be assigned to the engine alone.
- Rule R3 (faster than llama.cpp) is NOT COMPARABLE: L did not answer `x4_60_cold`. The single-stream part alone, derived: V first token 0.636 and decode 1.1095 of L (both bars met), K 0.623 and 1.0988 (misses the 1.10 decode bar by 0.001).
- Arm X (262,144 limit) ran only `single189_cold` and `x4_189_cold`, so rule R1 was not run for X. The client cap of `x4_189_cold` was cut from 7,200 s to 5,604 s by the arm time left; the cell finished in 907 s, inside the cut cap.
- Arm order was L, V, K, X, not randomised; the V arm ran its cells after L's, so run order, page cache (MemAvailable 40.4 GiB at the V arm's lowest, 34.9 GiB at K's) and one seed are confounded with the arm.

## What this run is

- Times (UTC): Flash-Next service stop issued 2026-12-30T23:46:34Z; arm L launched 23:46:55Z (cells to 00:18:44Z); arm V 00:18:45Z to 00:51:24Z; arm K to 01:31:31Z; arm X to 01:52:48Z; service restored and checked 2026-12-31T01:54:00Z (`RESTORE_STATUS=OK`). The service was down 7,646 s (2 h 7 min 26 s). `artifacts/events.jsonl`, `artifacts/harness.log`, `artifacts/restore.log`.
- Arms and flags: `artifacts/arm-*/cmdline.txt` (scrubbed: the model directory shows as `<path>`).
- Prompts: synthetic text built to a target token count, five needle codes per long prompt (6 to 94 percent depth, codes unique per prompt), then a count from 1 to 200 so each stream ends at its 400 output tokens; thinking off (`enable_thinking` false at top level and in the template kwargs), temperature 0. The prompt files (13 MB) and the generator are not published; the manifest of sizes and hashes is `artifacts/prompts-manifest.json` with `prompts-MANIFEST_SHA256`, and each row carries `prompt_sha256`.
- Cells and names: `single96_cold` and `single96_warm` (98,304-token prompt, the warm cell repeats the same prompt), `single128_cold` (131,072), `x4_60_cold` (four distinct prompts of about 61,400 tokens sent at once), `x4_96_cold` and `x4_96_warm` (four of about 98,300), `x4_128_cold` (K only, four of about 131,050), `single189_cold` and `x4_189_cold` (X only, about 188,850), and `short_during_long_prefill` (L, V, K): one 2K-token prompt alone on an idle server, then a 98K-token prompt, and a different 2K-token prompt sent 10 s after the long one began (needs the long prompt's first token at least 5 s after the short send to count; all three were valid). The cell directory `short_during_long_prefill_s1` was named differently in the harness; the name was changed in the published copies and the harness's own `voice`-named key became `short_during_long`.
- Per cell the folders under `artifacts/arm-*/cells/` hold the per-request rows (`rows.jsonl`), the cell record (`cell.json`), the harness verdict (`verdict.json`), metric snapshots before and after (`snap_before.json`, `snap_after.json`), 10 s polls of the server's counters (`poll.jsonl`), a server log slice summary (`log_slice.json`) and the streams' first answer text (`stream*.txt`).
- `recompute_long.py` (entry `artifacts/` folder) recomputes the per-cell figures, the rules, the K against V ratios, the step analysis, the L log arithmetic and the sampler peaks from these files.
- The harness's own summary file and the analyst's text are not published; `recompute_long.py` reproduces the figures the README quotes (output `recompute-long-output.txt` in the entry's `artifacts/` folder).

## Not established

- Why K `x4_96_warm` reused one stream of four (86,016 tokens) and not the other three, and why V `single96_warm` and `x4_96_warm` reused nothing: not tested.
- Whether the 2.8 to 3.0 t/s would be higher at another chunk value: not run.
- Whether L would pass x4_60 with `--cache-ram` above 0 or idle-slot clearing on: not run.
- Harness review status is not in these files; the README states it.

## Scrubbing

Home paths became `$HOME`, other absolute local paths `<path>`, the host name `<host>`, the user name `<user>`, the loopback address `localhost`, other addresses `<ip>`; the repository's scrub patterns were applied; the sampler and clock logs are gzip files and the llama.cpp server log is gzip. Nothing else was edited except the cell name described above.

## Values the harness summary held (recomputed, numbers and units only)

Source: `artifacts/recompute_harness_values.py`, output `artifacts/recompute-harness-values-output.txt`, from `artifacts/arm-*/server_info.out`, `resources.json`, `buffers.json` and `cells/<cell>/snap_before.json` and `snap_after.json`. Banner chunk value 896 in V, K and X (arm L has no banner value in its files). `gtt_check` field of `server_info.out`: CONFIRMED in K and X, absent in V. KFD `evicted_ms` maximum over the arm: 0 in V, K and X; arm L has no such value in its files. Arm L KV buffers: 2,040.0 MiB per card on both cards (n_ctx 262,144, kv_unified true, 4 slots; `buffers.json`).

Per cell, server resident memory after the cell (MiB), disk read by the server during the cell (GiB, `/proc/PID/io` read_bytes after minus before) and the change of KFD `evicted_ms`:

| arm | cell | RSS after MiB | disk read GiB | KFD evicted ms |
|---|---|---|---|---|
| L | short_during_long_prefill_s1 | 3462.9 | 0.07 | n/a |
| L | single128_cold_s1 | 2626.2 | 0.38 | n/a |
| L | single96_cold_s1 | 1939.3 | 0.92 | n/a |
| L | single96_warm_s1 | 1956.1 | 0.00 | n/a |
| L | x4_60_cold_s1 | 2276.9 | 0.06 | n/a |
| L | x4_96_cold_s1 | 2640.2 | 0.29 | n/a |
| L | x4_96_warm_s1 | 2716.3 | 0.03 | n/a |
| V | short_during_long_prefill_s1 | 278.3 | 0.05 | 0 |
| V | single128_cold_s1 | 278.4 | 0.44 | 0 |
| V | single96_cold_s1 | 277.5 | 1.44 | 0 |
| V | single96_warm_s1 | 277.5 | 0.00 | 0 |
| V | x4_60_cold_s1 | 278.3 | 0.34 | 0 |
| V | x4_96_cold_s1 | 278.3 | 0.25 | 0 |
| V | x4_96_warm_s1 | 278.3 | 0.00 | 0 |
| K | short_during_long_prefill_s1 | 327.5 | 0.04 | 0 |
| K | single128_cold_s1 | 326.5 | 0.44 | 0 |
| K | single96_cold_s1 | 325.5 | 1.44 | 0 |
| K | single96_warm_s1 | 325.5 | 0.00 | 0 |
| K | x4_128_cold_s1 | 327.6 | 0.20 | 0 |
| K | x4_60_cold_s1 | 327.0 | 0.34 | 0 |
| K | x4_96_cold_s1 | 327.6 | 0.25 | 0 |
| K | x4_96_warm_s1 | 327.6 | 0.00 | 0 |
| X | single189_cold_s1 | 5599.8 | 1.77 | 0 |
| X | x4_189_cold_s1 | 5750.1 | 0.72 | 0 |
