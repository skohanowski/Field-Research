# Method: how throughput and the aider benchmark were measured

This page describes what the harness did in the runs published here. It is a description, not a binding protocol: it was written after the first runs and enforces nothing. Entries explain any cell name that is not listed here.

## What was not run, and what is not here

- **OpenCode probes: harness not in this repository; no probe result is published.** Six agent probes were planned for each configuration of entry 0008 and recorded as not-run in its four matrix runs. A quality report outside this repository describes a rerun of six probes against entry 0004's server (arm a27) from another machine on 2026-11-09, 11:18 to 11:26 UTC; its outputs were not kept here and no figure from it is used.
- **Not included:** the benchmark client `bench_conc.py`, the thermal publisher service, the original guard script and the OpenCode harness. The scripts in this folder are consolidated, parameterised copies written from the launchers of the first runs. They are not the as-run scripts, so the cells cannot be repeated from this folder alone.
- **Not done:** no run-to-run variance study, no randomised order, no verification pass by a second party. Every result is single-operator and unverified.

## Cells in use

| cell | workload | metrics |
|---|---|---|
| `single12k_cold` | One request, prompt of about 12000 tokens, up to 600 output tokens, temperature 0, reasoning off. Seeds 0, 1, 2; each seed a different prompt, so nothing is cached. | time to first token, decode rate, tokens reused from cache, prompt tokens processed |
| `single12k_warm` | As above. Seed 0 primes the prompt cache and is excluded; seeds 1 to 3 are measured and should reuse the cached prefix. | as above |
| `x4_cold` | Four simultaneous requests of about 12000 tokens each, up to 400 output tokens, temperature 0, reasoning off. Seeds 0, 1, 2. | per-stream decode rate, aggregate rate over the call, first token per stream |
| `x4_warm` | As `x4_cold`; seed 0 primes the cache and is excluded. | as `x4_cold` |
| `aider_polyglot_subset60` | A fixed subset of 60 exercises, 10 each in C++, Go, Java, JavaScript, Python and Rust ([aider-subset60.txt](aider-subset60.txt)); whole-file edit format, 2 tries, 4 threads, temperature 0, no repository map, no streaming. | exercises passed within two tries, passed on the first try, malformed responses, wall time |
| `opencode_probes` | Planned only; see above. | none |

Other names seen in entries: `x3_cold`, `x3_warm`, `x2_cold`, `single78k_cold`, `interference_2x40k_cold` (two cold requests of about 40000 tokens, the second starting when the first emits its first token), `server_launch`, `server_load`, `spec_decode_acceptance`. Each entry's Setup or Results explains the ones it uses.

## Procedure as run

- Timed cells: the client is called once per seed in the foreground with a 580 s timeout, with `--no-think`, so reasoning is off. Single-stream cells issue one request per call, four-stream cells four simultaneous requests.
- Aider: one run per configuration in the benchmark container (12 GB memory limit), `--edit-format whole --tries 2 --threads 4`, harness commit `5dc9490`, version `0.86.3.dev`. Model settings pin whole-file format, no repository map, temperature 0 and no streaming for the served alias. Requests running past about 600 s were cancelled by the client; the configured timeout itself was not read and is unknown.
- Per configuration: check preconditions (no server running, fresh run directory, minimum start-to-start gap, thermal guard), launch the server and poll `/health` every 10 s up to 1200 s, send one 16-token warm-up request, run the four timed cells (guard before every seed, a thermal snapshot every 20 s during a call), run the aider cell on the same server instance, stop the server.
- Reported values are medians over measured rows: all rows of a cold cell, seeds 1 to 3 of a warm cell. Four-stream per-stream values are pooled over the streams of all measured seeds; the aggregate is the median over seeds. Minimum and maximum are kept in each results.jsonl line.

## Cool-down and thermal guard as implemented

- **Cool-down.** The launchers (not included) stored the start time in a marker file and refused to start a server less than 900 s after the previous start. This is a minimum start-to-start gap only. Idle time after a server stops, GPU temperature and clock state were not checked. In the entry 0008 matrix the servers ran back to back, with about a minute or less between the last record of one and the next launch; stop times were not recorded.
- **Guard.** [thermal_guard.sh](thermal_guard.sh) queries a local thermal publisher and aborts if the publisher is unreachable or reports a problem, if the smallest margin between a sensor's critical limit and its reading is below `MIN_MARGIN_C` (default 15 C), if available memory is below `MIN_MEM_GIB` (default 6 GiB), or if the last 40 kernel-log lines mention an amdgpu ring, reset or lost message (or cannot be read). The Strata launcher of entry 0008 did not call it. The `GPU throttle` status field was recorded in each arm's health-thermal.txt and not analysed.
- **Clock state.** GPU performance level was switched from `auto` to `manual` before the matrix; the level used while measuring is not recorded (see [hardware/v620x2-vm.md](../hardware/v620x2-vm.md)).

## Comparing configurations

Compare two configurations in a cell only when they share model files and quantisation, slots and context per slot (entry 0008 used 4 slots of 49152 tokens), reasoning setting and prompt sizing. Compare aider scores only on the exercises every compared run finished, and state the count. A warm row counts as warm only if its rows show reused prompt tokens (`cache_n` above zero); otherwise it measured cold prefills and is flagged. Medians are per server instance, never pooled across instances. Order was not randomised, so position in the sequence, server uptime and page-cache state are confounded with the configuration.

## Metrics

| metric | definition |
|---|---|
| `ttft_s` | seconds from request start to the first streamed content token |
| `decode_tps` | completion tokens divided by the time from first to last token, per stream |
| `aggregate_tps` | four-stream cells: total completion tokens divided by the wall time of the call, including prefill |
| `cache_n`, `prompt_n` | prompt tokens reused from the cache, and processed, per request |
| `pass_num_1`, `pass_num_2` | exercises passed on the first try, and within two tries |

A run stopped by hand or whose server died is recorded `aborted` with the cause; rows whose client status is not `ok` are excluded from medians.

## Scripts and variables

All scripts are MIT-licensed. Defaults are in each script header, and default paths are made absolute before a script changes directory.

| script | purpose | variables (default) |
|---|---|---|
| [run_cells.sh](run_cells.sh) | per-seed client calls for the four timed cells | `ARM_KIND`, `CELL`, `PHASE` (required); `SEEDS`; `BENCH_CONC` (`./bench_conc.py`); `BASE_URL` (`http://localhost:8400`); `MODEL_ALIAS`; `OUT_DIR`; `CALL_TIMEOUT_S` (580); `THERMAL_GUARD` |
| [run_aider.sh](run_aider.sh) | the 60-exercise aider subset in the benchmark container | `SETTINGS_FILE` (required); `MODEL_ID`; `PORT` (8400); `BASE_HOST`; `THREADS` (4); `SUBSET_DIR`; `RESULTS_DIR`; `AIDER_IMAGE`; `DOCKER` |
| [thermal_guard.sh](thermal_guard.sh) | fail-closed guard before each launch and seed | `THERMAL_URL`, `MIN_MARGIN_C` (15), `MIN_MEM_GIB` (6), `DMESG_CMD` |
