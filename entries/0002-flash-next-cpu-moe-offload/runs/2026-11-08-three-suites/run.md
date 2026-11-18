---
status: unverified
---

# Three suites: 12k cold, 78k cold and two-stream interference

Run status is `unverified`. No cell failed; five protocol cells were not run (placeholder rows dropped from `results.jsonl`).

## Purpose

Measure the configuration with the experts of 8 layers in host memory: single-stream prefill, decode and time to first token at two prompt lengths, and the decode rate of one stream while a second stream prefills a long prompt.
## Differences from procedure

- One slot (12k and 78k cells) or two slots (interference) in place of 4 slots of 49152 tokens (`../../procedure.md`).
- The 78k and interference cells have no protocol definition.
- Warm, four-stream, aider and OpenCode cells were not run.
- The as-run launcher, client and waiter scripts are not stored in this repository; `artifacts/start_server.sh` is a parameterised reconstruction of the launcher.

## Outcome

Failures and gaps first.

- **Not run.** `single12k_warm`, `x4_cold`, `x4_warm`, `aider_polyglot_subset60` and `opencode_probes`. No client call against any of the three servers other than the cold cells listed below.
- **Startup noise.** Each start logged kernel SVM mapping failures while loading: 867 at the moment the server turned healthy in all three starts, flat afterwards (`artifacts/S1_cold12k/monitor.log`, `S2_cold78k/monitor.log`). The raw kernel log was not kept for these starts. One health poll per start (S1 at 103 s, S3 at 121 s) returned HTTP 000 rather than 503 before the server became healthy (`artifacts/S1_cold12k/health_poll.log:10`, `artifacts/S3_overlap2x40k/health_poll.log:12`); the cause is not recorded.
- **First-touch rows.** Seed 0 of the 12k and 78k cells is the slowest row of its cell (prefill 408.8 and 428.4 t/s against 664.9 to 678.4 and 472.4 to 472.5 t/s for the other seeds), with 5.10 and 6.52 GB read from disk during the seed against at most 0.06 GB for the later seeds (`artifacts/S1_cold12k/analysis.txt`, `S2_cold78k/analysis.txt`).

Timeline, UTC, 2026-11-08, from the stored markers:

| Server | Launched | Healthy | Cell window (first guard to last telemetry) | Server gone |
|---|---|---|---|---|
| 1: `-c 32768 -np 1` | 02:07:41 | 02:11:16 (215 s) | 02:11:39 to 02:14:51 | 02:15:23 |
| 2: `-c 98304 -np 1` | 02:22:46 | 02:27:20 (274 s) | 02:27:33 to 02:38:04 | 02:38:06 |
| 3: `-c 196608 -np 2` | 02:38:34 | 02:41:37 (183 s) | 02:41:48 to 02:50:26 | 02:50:48 |

Results (all `unverified`; figures in `results.jsonl`, raw rows in `artifacts/S*/bench.jsonl`, the run's analysis in `artifacts/S*/analysis.txt`):

- **12k cold, n = 3.** Decode 16.25 t/s median (16.04 to 16.39), prefill 664.94 t/s median (408.84 to 678.42), first token 18.17 s median (17.81 to 29.54 s). Output lengths 494, 504 and 522 tokens, all stopped on end of text. (`results.jsonl:1`)
- **78k cold, n = 3.** Decode 13.73 t/s median (13.48 to 13.88), prefill 472.35 t/s median (428.44 to 472.47), first token 164.24 s median (164.19 to 181.07 s). Prompt 77501 to 77504 tokens. (`results.jsonl:2`)
- **Interference, 2 x 40k, seeds 0 and 1.** The first stream decoded at 0.115 and 0.125 t/s during the second stream's prefill window of 104.12 s (the first stream was decoding throughout the window, coverage 1.00 both seeds; its decode lasted about 151 s); over its whole decode 3.61 and 3.65 t/s. The second stream decoded at 11.67 and 12.13 t/s. Peak memory on the second GPU was 29792 MiB of 30704 MiB. (`results.jsonl:3`)

Other starts in the source directory, not part of this run: at 01:37 UTC a start without `--n-cpu-moe` and at 01:52 UTC a start with `--n-cpu-moe 4`. Both were stopped by hand before becoming healthy, after 10.6 and 2.4 minutes, on a rule that stops a start when kernel SVM failure messages exceed a threshold. The first belongs to entry [0003](../../../0003-flash-next-mmap-load-stall/README.md) and the second to the 4-layer run of this entry (`../2026-11-08-cold-12k/`).

Unit note: `results.jsonl` here stores memory in GiB. `vram_gib_after_gpu0/1` are the vendor tool's `MB` readings divided by 1024 (read as MiB, as for the 30704 MiB card size; for example 19955 to 19.49, 27290 to 26.65), and `rss_gib_after` is the process resident set from `/proc` in GiB (for example 13020232 kB to 12.42, stored as 12.4; the run's analysis files label it `RSS_GB`). `disk_read_gb*` keys are decimal GB (sectors read x 512 / 10^9; for example seed 0 of the 12k cell, 5.10).

## Source

Measurement files from the source run directory were copied into `artifacts/S1_cold12k/` (server 1), `artifacts/S2_cold78k/` (server 2) and `artifacts/S3_overlap2x40k/` (server 3), with absolute paths replaced by variables. Full server logs (48 to 84 KB each) and prompt text are not copied; the prompt SHA-256 of each request is in `bench.jsonl`, and the corpus hash check result is in `corpus_sha.txt`.
