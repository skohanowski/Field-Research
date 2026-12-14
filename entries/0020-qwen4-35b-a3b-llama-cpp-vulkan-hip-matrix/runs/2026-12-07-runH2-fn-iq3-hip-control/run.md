# Run 2026-12-07-runH2-fn-iq3-hip-control

- Harness run folder name: `2026-12-07-runH2-fn-iq3-hip-control` (same as this folder). Short label in the entry: H2. Same-night control for the HIP arms.
- Launch (UTC): 2026-12-07T02:40:22Z; healthy after 55.4 s; aider started 2026-12-07T02:52:00Z; server stopped 2026-12-07T04:13:53Z (`artifacts/start.time`, `healthy.time`, `aider_start.time`, `stop.time`).
- Model: Qwen3.8-Flash-Next UD-IQ3_XXS, 4 shards (10,946,618; 49,946,027,488; 4,869,325,888 and 28,800,138,432 bytes); the four sizes, modification times and sha256 values in `artifacts/invariants.txt` equal those in 0016's M2 `invariants.txt`; the sha256 values were looked up by file name in the harness's VERIFY.md (not in this repository) by the launch script, not computed at run time; alias `local-flash-next-iq3-hip`.
- Engine: llama.cpp HIP, upstream b13035, commit 8e821c7292c94a291e9b8e8ae4b4bf0debcb0e5b, binary sha256 e391adbc2031a1459b5c91903c322da01becaa0afcb399a0e45ccbfed554ba6c, working tree clean at launch (`artifacts/invariants.txt`). This is not the build of entry 0016 (6ef57cca0890d25e883a918bfc047ce42743434f, b12191): it lacks that build's one local patch commit.
- Command line (`artifacts/cmdline.txt`, paths replaced by placeholders), identical flag for flag, per the operator's comparison with the M1 command line of the 2026-11-29 harness (not part of this repository), to 0016's M-arm line except the binary, `-m`, `--alias`, and the HIP environment in place of `-dev` and the Vulkan device list: `HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0 <llama-server> -m <first shard> --alias local-flash-next-iq3-hip -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4 --host localhost --port 8401`
- Conditions: GPU ECC off, 32,752 MiB (31.98 GiB) per card; amdgpu `lockup_timeout` 2000,10000,2000,2000 (`artifacts/clock_check_start.txt`); kernel 6.8.0-151-generic, amdgpu module 7.1.9.31600000, Mesa 25.2.8 RADV (`environment.md`); same boot as entries 0018 and 0019 (guard baseline epoch 1796063557 in `artifacts/invariants.txt`); the GPU performance level was not recorded at launch (the test plan records `auto`, read on 2026-12-06 before the runs, `artifacts/TEST_PLAN.md` section 5).
- Environment capture: at run time, 2026-12-07T02:41:28Z, after the server was healthy.
- Launch gap: 186 s after the previous server stopped (the plan asked for 600 s; 0016's M arms had 10.2 to 10.4 min between a stop and the next start).

## Figures (second-agent recomputation, `artifacts/verification.md`)
| figure | value |
|---|---|
| cold single-stream decode | 21.32 t/s |
| first token, cold single-stream (12k prompt) | 8.98 s |
| warm single-stream first token | 1.49 s |
| four warm streams, aggregate | 49.9 t/s (per call 49.92 / 50.30 / 49.66) |
| mean warm multi-stream first token | 4.72 s (per call 4.718 / 4.693 / 5.193) |
| aider subset 60 | 42 of 60 within 2 tries, 23 on the first try, 60 finished, 0 malformed responses (0 exercises), 0 error outputs, 0 exhausted context windows |

All 35 cell rows have status ok, finish reason `stop` 8 and `length` 27 (the four-stream rows reach their 400-token cap); every measured warm row reused 11040 prompt tokens (`cache_n`) in the one-stream cells and 11040 to 11046 in the four-stream cells; 36 requests in the count window (`artifacts/count_requests.out`); peer-traffic check 162 of 162 samples ok during aider; kernel/guard events: none (`artifacts/kernel_events.txt` is empty, `guard_end.rc` 0); fit verdict: UNVERIFIED, rc 3 (the parser reads Vulkan log lines only and assumes 30,704 MiB (29.98 GiB) per card); the HIP server log's own buffer lines are in `artifacts/server-log-startup.txt`.
Corrections to RESULT.md: none: all six figures equal the operator's RESULT.md at its rounding (RESULT.md prints decode as 21.3). RESULT.md figures are partly computed by hand; where they differ the second agent's are used.
Reasoning off: `thinking = 0` in server.log and 0 reasoning chunks on all 35 rows; the warm-up reply begins with a literal empty think block (`artifacts/cells/warmup.json`); the cell rows keep no reply text, so replies of the timed cells were not read; no aider chat-history file of the 60 contains `<think` (second agent's count).

## Deviations from 0016's M-arm sequence and slips
- Engine, model and boot as above; the fit verdict script is the unchanged 0016 one.
- Aider was started detached with `--cidfile` added to the M command, a per-arm model-settings file with the fields of 0016's entries (whole-file edit format, no repository map, temperature 0, no streaming) and a per-arm alias; cap 10,800 s, not reached. The warm-up request is made by the cells script, not as a separate step. `bench_warm.jsonl` marks `primer: true` on rows that are not seed 0; the operator excluded seed 0 only, as method/README.md defines, and the second agent selected warm rows by seed.
- The operator ran the steps by hand with the harness's scripts, not `run_arm.sh`, `summarize_arm.py` or `compare.py`.
- No `aider.rc` was written, because the call was not wrapped in a script that captured the exit code; the aider container exit code is unknown. `aider/stats.txt` and the `--stats` block of the aider output are complete (60 test cases). The aider end epoch was taken by the operator after the container had gone, about 9 s after `stats.txt` was last written.
- `cells.rc` was written by the operator as 0 after the detached loop (`cells_chain.txt` shows rc 0 for each step); it is not a harness output.
- `environment.md` prints `ROCm: unavailable` in its runtime section although this arm ran the HIP backend (server.log lists ROCm0 and ROCm1); the HIP runtime version is not recorded.
- Two scratch scripts used for figure computation were left outside the run directory and are not published.
- One server launch and one run of each cell and of aider; run-to-run variance is unknown.

## Files
`artifacts/`: RESULT.md (operator note, UNVERIFIED), verification.md, cmdline.txt, invariants.txt, props.json, model-settings.yml, `cells/` (bench_cold.jsonl, bench_warm.jsonl, bench_cmds.txt, bench_rc.txt, guard_runs.txt, sent_requests.log, warmup.json), `aider/` (stats.txt, command.txt, exercise-results.tsv: one row per exercise from aider's per-exercise result files, totals equal to stats.txt), fit_verdict_postload/end (.out, .rc), count_requests.out, peers_check.out, guard files, kernel_events.txt, sampler.log, health_poll.log, timing markers, server-log-startup.txt (the first lines of the server log up to the warm-up request).
Also in `artifacts/`: the full scrubbed `server.log` and `aider-histories/<language>/<exercise>.aider.chat.history.md` (60 files). Not copied: amd-smi samples, peer-traffic samples, the aider container output, request and response bodies.
