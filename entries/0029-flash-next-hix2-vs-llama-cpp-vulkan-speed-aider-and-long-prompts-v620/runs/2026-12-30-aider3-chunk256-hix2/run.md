# Run 2026-12-30-aider3-chunk256-hix2

## Failures and gaps first

No cell failed, was aborted or was not run among the 3 rows of this folder. The planned environment steps `S1.env` and `SESSA.env` were not reached (state not-reached in artifacts/steps.tsv, no reason recorded), so this run has no environment capture beyond the run-time record.

## What this run is

- Label `hix2-SESSA`, harness label of the GPU window (feasibility study of Qwen3.8-Flash-Next on hix2, two V620; one harness folder and one window per export, the tag is in the folder name). Planned steps of this run: S1.env, SESSA.aider, SESSA.calib, SESSA.env, SESSA.launch.
- Times (UTC), from the harness's run-time record: start 2026-12-30T19:30:18Z, stop 2026-12-30T20:49:55Z, 4777.6 s.
- Kernel GPU events in the interval: 0 (artifacts/kernel_events.txt).
- Engine: hix2 serve, source build, session `SESSA`; the flags and environment are in environment.md and artifacts/server.json. Weights: Qwen3.8-Flash-Next FITQ 3.21bpw, **not the quantisation of the llama.cpp baseline**.
- Server launches of this session in the window: 1.
- **This window differs from earlier windows of the same aider run in the engine binary and in the server environment (the exact variables are in environment.md)**: Differences from the scored run of 0028 (window 2: 48 of 60 within two tries, 28 first try, 6817 s): (1) engine binary sha256 6a144517f5f1749632ba2f867aaa59f0202ae3097c6d263df65eb31f88572fed, the clean speed build of upstream fba1ca4 plus patch 0003 only, without the HIX2_KV_TRACE instrumentation (window 2: sha256 8e662aee9c9c979a05a320f0d00c583064537c625185489ccbff1e312a36ec1d, built at 2d010ca, fba1ca4 plus the trace instrumentation plus the same patch), with its own hsaco directory (all 84 files differ by sha256 from window 2's); patch 0003 sha256 e13b28f065c7d4c212cfe98ca5d2b7d605808d63f73afd26fbe8972be3bebce6 (src/model/qwen4/engine.zig only); (2) server environment HIX2_QWEN4_MIXED_PREFILL_CHUNK=256 and no HIX2_KV_TRACE (window 2: HIX2_KV_TRACE=1 and no chunk variable); the aider run's full server log has 0 [hix2-kvtrace] lines; 256 is the value of arm T of the speed run. Every other server and aider argument, the checkpoint (FITQ 3.21 bpw), the image, the exercises, threads, thinking, temperature 1.0, limits and timeouts are the same as in window 2

## How the cell was run

- The aider cell ran with the command and settings in `artifacts/aider/command.txt` and `artifacts/aider/model-settings.yml`; the entry's `procedure.md` lists them.
- Residency of the n-gram table's byte range (48.28 GiB of the checkpoint file) in the page cache, from mincore before and after the server load (`artifacts/ngram_cache.jsonl`):

| step | phase | resident GiB | of GiB |
|---|---|---|---|
| SESSA.launch | before_load | 0.0 | 48.28 |
| SESSA.launch | after_load | 0.0 | 48.28 |

- Per-process KFD eviction time (`evicted_ms`, sysfs, sampled at 1 Hz) is in `artifacts/kfd_evicted.json`.

## Names

| name | meaning |
|---|---|
| `server_launch` | start of the server of the session: time to healthy, banner values, peak resident memory |
| `first_request_7x6` | one short chat request before the aider run; the answer is in artifacts/first_answer.txt |
| `aider_polyglot_subset60` | method/README.md's cell, run with the settings of entry 0024 fn-iq3-xxs-1.0; the settings used are in artifacts/aider/stage_settings.txt and the ones not matched in results.jsonl (`not_matched_to_entry_0024`) |

## Cells

| cell | status | key figures | source |
|---|---|---|---|
| `server_launch` | worked | healthy_s 134.5 | artifacts/server.json, artifacts/rec.json, state/steps |
| `first_request_7x6` | worked | none | artifacts/first_answer.txt |
| `aider_polyglot_subset60` | worked | passed_within_2_tries 46; exercises_finished 60 | artifacts/aider/stage_status.txt, artifacts/aider/stage_report.txt, artifacts/aider/stats.txt, artifacts/aider/exercise_finish_times.tsv |

## Not established

- No cause is stated for any failure above; the counts and the raw files are what this run offers. A cause that was not established stays unestablished.
- Order of cells and sessions was not randomised; server uptime, page-cache state and position in the sequence are confounded with the configuration.
- Harness review status is not in these files; the person who writes the README states it.

## Scrubbing

Home paths became `$HOME`, other absolute local paths `<path>`, the host name `<host>`, the user name `<user>`, the loopback address `localhost`, other IP addresses `<ip>`; the repository's scrub pattern files were applied; `chunk_log` and `chunk_ms` (per-chunk times) were removed from the published rows for size. Nothing else was edited.
