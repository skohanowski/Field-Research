# Run 2026-12-30-hix2-speed

hix2 against llama.cpp Vulkan on Flash-Next, the repository's existing speed cells (method/README.md), three servers one after another on the same two V620 cards.

## Failures and gaps first

- No cell failed and no arm died. One cell of arm H has a non-OK verdict: `interference_2x40k_cold` is `WINDOW_PARTIAL` (both seeds). The decode rate of the running stream while the second prompt was read was measured over 62 and 60 percent of the neighbour's prefill time (51.2 of 82.4 s in seed 0, 46.8 of 78.6 s in seed 1); the running stream finished before the neighbour's first token. Coverage is the share of the neighbour's prefill time (its send to its first token) that the running stream's decode spanned; the client required at least 0.9 and 10 s. The harness's own summary file is not published; the per-seed rows in results.jsonl and `artifacts/recompute-speed-output.txt` in the entry's `artifacts/` folder are the figures.
- One seed set per arm: three cold seeds, three warm seeds after a primer, three four-stream batches, two interference seeds. No arm was repeated. Arm order was L, then H, then T, not randomised; page-cache state and server uptime are confounded with the arm.
- Arm L ran llama.cpp with the flags of entry 0011's `vulkan-base-sidecar` run plus `--spec-type none` (`-np 4 -c 196608 -b 4096 -ub 1024`, four slots of 49,152 tokens). Prompts of more than 49,152 tokens were not run in this folder.
- Arms H and T ran with `--max-seq-len 49152` per slot. Prompts above that were not tried.
- The model files differ: arm L is UD-IQ3_XXS (77.87 GiB, llama.cpp log `file size`), arms H and T are FITQ 3.21 bpw (98.52 GiB file). Any speed difference between L and H or T is engine and quantisation together.

## What this run is

- Arms: `L` llama.cpp Vulkan b12191 (`6ef57cca0`), `H` hix2 (upstream fba1ca4 plus local patch 0003, clean build without trace, binary sha256 `6a144517...`) with its defaults, `T` the same binary with `HIX2_QWEN4_MIXED_PREFILL_CHUNK=256` and nothing else changed. Server command lines: `artifacts/arm-*/cmdline.txt`; the hix2 environment is `env -i` plus the variables in `artifacts/arm-*/hix_env.txt`.
- Times (UTC), from `artifacts/arm-*/launch.txt`, `server_stop.txt`, `artifacts/events.jsonl` and `artifacts/harness.log`: service stop issued 2026-12-30T17:52:05Z; arm L launched 17:52:26Z, cells to 18:08:50Z; arm H launched 18:08:52Z, stopped 18:28:11Z; arm T launched 18:28:13Z, stopped 18:41:53Z; service restored and checked 18:44:55Z. The Flash-Next service was down 3,170 s.
- Client: the original `bench_conc.py` (sha256 `e9570eeb...`), temperature 0, reasoning off (`--no-think` and a top-level `enable_thinking` false, so both engines get the same body), one foreground call per seed, 580 s per call for arm L and 1,500 s for H and T. Prompts: the same prompt text and character counts in all three arms (row `prompt_sha256` equal across arms); llama.cpp counts about 12,066 tokens, hix2 two fewer.
- Cells: `single12k_cold` (seeds 0 to 2), `single12k_warm` (seed 0 primes, seeds 1 to 3 measured), `x4_cold`, `x4_warm` (four streams, 400 output tokens), `interference_2x40k_cold` (two cold prompts of about 40,000 tokens, the second sent at the first one's first token, up to 1,500 output tokens, seeds 0 and 1).
- Selection and medians as in method/README.md: all ok rows of a cold cell, seeds 1 to 3 of a warm cell, per-stream values pooled over streams, aggregate and batch wall medians over batches, first token mean and worst per batch then the median over batches. `recompute_speed.py` in the entry's `artifacts/` folder recomputes every figure of results.jsonl from the published per-request rows.
- Not published: the per-chunk time lists (`chunk_log`) of each row, removed for size; the client's own stdout files; the full prompt text.

## Cells

See results.jsonl: one line per arm and cell, with the source file named in each line.

## Not established

- No cause is stated for any difference between arms; the counts and the raw rows are what this run offers.
- Harness review status is not in these files; the README states it.

## Scrubbing

Home paths became `$HOME`, other absolute local paths `<path>`, the host name `<host>`, the user name `<user>`, the loopback address `localhost`, other addresses `<ip>`; the repository's scrub patterns were applied; `chunk_log` and `chunk_ms` were removed from the published per-request rows. Nothing else was edited.

## Values the harness summary held (recomputed, numbers and units only)

Source: `artifacts/recompute_harness_values.py`, output `artifacts/recompute-harness-values-output.txt`, from the rows in `artifacts/arm-*/std/<cell>/bench.jsonl` and the 0011 rows `0011-flash-next-mtp-llama-cpp/runs/2026-11-18-vulkan-base-sidecar/artifacts/cells/<cell>/bench.jsonl`. Rows with `prompt_sha256` equal to the 0011 row of the same seed and stream, of the rows both runs have:

| cell | L | H | T |
|---|---|---|---|
| single12k_cold | 3 of 3 | 3 of 3 | 3 of 3 |
| single12k_warm | 4 of 4 | 4 of 4 | 4 of 4 |
| x4_cold | 12 of 12 | 12 of 12 | 12 of 12 |
| x4_warm | 16 of 16 | 16 of 16 | 16 of 16 |
| interference_2x40k_cold | 4 of 4 | 4 of 4 | 4 of 4 |
