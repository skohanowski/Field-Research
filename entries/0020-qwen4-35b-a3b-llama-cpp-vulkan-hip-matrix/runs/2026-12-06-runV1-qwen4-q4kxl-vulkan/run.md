# Run 2026-12-06-runV1-qwen4-q4kxl-vulkan

- Harness run folder name: `2026-12-06-runV1-qwen4-q4kxl-vulkan` (same as this folder). Short label in the entry: V1. Qwen4-35B-A3B arm.
- Launch (UTC): 2026-12-06T21:55:50Z; healthy after 37.5 s; aider started 2026-12-06T22:03:00Z; server stopped 2026-12-06T22:51:55Z (`artifacts/start.time`, `healthy.time`, `aider_start.time`, `stop.time`).
- Model: Qwen4-35B-A3B UD-Q4_K_XL, 2 shards (24,719,106,144 and 11,520,258,240 bytes; sha256 in `artifacts/invariants.txt` and `../../artifacts/VERIFY.md`); alias `local-qwen4-35b-a3b-q4kxl-vulkan`.
- Engine: llama.cpp Vulkan, upstream b13035, commit 8e821c7292c94a291e9b8e8ae4b4bf0debcb0e5b, binary sha256 77a66556a105024e0330650526d40adbd27d44b204d461239dcfd672674efb1c, working tree clean at launch (`artifacts/invariants.txt`). This is not the build of entry 0016 (6ef57cca0890d25e883a918bfc047ce42743434f, b12191): it lacks that build's one local patch commit.
- Command line (`artifacts/cmdline.txt`, paths replaced by placeholders), identical flag for flag, per the operator's comparison with the M1 command line of the 2026-11-29 harness (not part of this repository), to 0016's M-arm line except the binary, `-m`, `--alias`: `GGML_VK_VISIBLE_DEVICES=0,1 <llama-server> -m <first shard> --alias local-qwen4-35b-a3b-q4kxl-vulkan -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4 --host localhost --port 8401`
- Conditions: GPU ECC off, 32,752 MiB (31.98 GiB) per card; amdgpu `lockup_timeout` 2000,10000,2000,2000 (`artifacts/clock_check_start.txt`); kernel 6.8.0-151-generic, amdgpu module 7.1.9.31600000, Mesa 25.2.8 RADV (`environment.md`); same boot as entries 0018 and 0019 (guard baseline epoch 1796063557 in `artifacts/invariants.txt`); the GPU performance level was not recorded at launch (the test plan records `auto`, read on 2026-12-06 before the runs, `artifacts/TEST_PLAN.md` section 5).
- Environment capture: at run time, 2026-12-06T21:56:34Z, after the server was healthy.
- Launch gap: n/a (the previous event was the failed Q1 launch).

## Figures (second-agent recomputation, `artifacts/verification.md`)
| figure | value |
|---|---|
| cold single-stream decode | 51.64 t/s |
| first token, cold single-stream (12k prompt) | 5.89 s |
| warm single-stream first token | 0.92 s |
| four warm streams, aggregate | 90.4 t/s (per call 90.93 / 81.89 / 90.44) |
| mean warm multi-stream first token | 3.36 s (per call 3.362 / 3.287 / 3.873) |
| aider subset 60 | 19 of 60 within 2 tries, 6 on the first try, 60 finished, 0 malformed responses (0 exercises), 0 error outputs, 0 exhausted context windows |

All 35 cell rows have status ok, finish reason `stop` 9 and `length` 26 (the four-stream rows reach their 400-token cap); every measured warm row reused 11051 prompt tokens (`cache_n`) in the one-stream cells and 11051 to 11057 in the four-stream cells; 36 requests in the count window (`artifacts/count_requests.out`); peer-traffic check 97 of 97 samples ok during aider; kernel/guard events: none (`artifacts/kernel_events.txt` is empty, `guard_end.rc` 0); fit verdict: `fits` (B = 12.99 and 13.93 GiB per card, from `artifacts/fit_verdict_postload.out`; computed against 30,704 MiB (29.98 GiB) per card, which is less than the 32,752 MiB the cards hold).
Corrections to RESULT.md: none: all six figures equal the operator's RESULT.md at its rounding (RESULT.md prints decode as 51.6). RESULT.md figures are partly computed by hand; where they differ the second agent's are used.
Reasoning off: `thinking = 0` in server.log and 0 reasoning chunks on all 35 rows; the warm-up reply begins with a literal empty think block (`artifacts/cells/warmup.json`); the cell rows keep no reply text, so replies of the timed cells were not read; no aider chat-history file of the 60 contains `<think` (second agent's count).

## Deviations from 0016's M-arm sequence and slips
- Engine, model and boot as above; the fit verdict script is the unchanged 0016 one.
- Aider was started detached with `--cidfile` added to the M command, a per-arm model-settings file with the fields of 0016's entries (whole-file edit format, no repository map, temperature 0, no streaming) and a per-arm alias; cap 10,800 s, not reached. The warm-up request is made by the cells script, not as a separate step. `bench_warm.jsonl` marks `primer: true` on rows that are not seed 0; the operator excluded seed 0 only, as method/README.md defines, and the second agent selected warm rows by seed.
- The operator ran the steps by hand with the harness's scripts, not `run_arm.sh`, `summarize_arm.py` or `compare.py`.
- Telemetry: `amd-smi monitor -p -t -u -m -v -w 5 --csv` was started 3 s before the launch (the command is reconstructed, not copied from an earlier run). `amdsmi.csv` is not copied.
- The aider command was piped in from Windows with CRLF line endings; the operator checked `aider/command.txt` afterwards (no carriage returns) and the container ran the intended command.
- The previous start, on the old build, was the failed Q1 launch 5,013 s earlier (`launch_epoch.txt`; the operators' RESULT.md says 5,001 s); no idle wait was imposed after the production server was stopped (the production server had been stopped at 21:54Z; launch at 21:55:50Z). Whether the first load of the quant read from disk or the page cache is unknown.
- One server launch and one run of each cell and of aider; run-to-run variance is unknown.

## Files
`artifacts/`: RESULT.md (operator note, UNVERIFIED), verification.md, cmdline.txt, invariants.txt, props.json, model-settings.yml, `cells/` (bench_cold.jsonl, bench_warm.jsonl, bench_cmds.txt, bench_rc.txt, guard_runs.txt, sent_requests.log, warmup.json), `aider/` (stats.txt, command.txt, exercise-results.tsv: one row per exercise from aider's per-exercise result files, totals equal to stats.txt), fit_verdict_postload/end (.out, .rc), count_requests.out, peers_check.out, guard files, kernel_events.txt, sampler.log, health_poll.log, timing markers, server-log-startup.txt (the first lines of the server log up to the warm-up request).
Also in `artifacts/`: the full scrubbed `server.log` and `aider-histories/<language>/<exercise>.aider.chat.history.md` (60 files). Not copied: amd-smi samples, peer-traffic samples, the aider container output, request and response bodies.
