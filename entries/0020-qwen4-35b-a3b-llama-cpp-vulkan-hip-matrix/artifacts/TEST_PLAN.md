Note added 2026-12-12: this file is a pre-run snapshot of the plan as written on 2026-12-06. It was not updated after the runs; for what was run and how it differed (for example BUDGET_S, which was 9,000 s in the runs), see the README and each run's `artifacts/invariants.txt`.

# TEST_PLAN: Qwen4-35B-A3B matrix, 2026-12-06 (same protocol as matrix-20261129, apples to apples with entry 0016's M runs)

Status: harness written and fixture-tested; NOTHING has been run for real. The owner approved: stopping flashnext.service (port 8400) for the
duration and restarting it afterwards, running in daytime, and these two quants. Target of the comparison: one new row per configuration in the
"All measured configurations" table of findings/model-performance.md, beside the four Flash-Next M rows of entry 0016.

Model: Qwen4-35B-A3B (general.architecture qwen4exp), unsloth/Qwen4-35B-A3B-GGUF revision 85a51187d937d87d799be9a10fa30732ee31432c,
UD-Q4_K_XL and UD-Q5_K_XL, two shards each, in <models>.

## 1. Arms and order

All arms: 4 slots x 49,152 tokens (`-c 196608`, no `--kv-unified`), `-b 4096`, SAMPLING=matrix (`--temp 0 --reasoning-format none`, reasoning off),
localhost:8401, the launcher's Flash-Next command line unchanged (section 5). Aider subset60 runs on EVERY arm.

| label | quant | -ub | role |
|---|---|---|---|
| Q1 | UD-Q4_K_XL | 1024 | comparable arm (0016's M-arm server command line) |
| Q2 | UD-Q5_K_XL | 1024 | comparable arm |
| Q3 | UD-Q4_K_XL | 512 | tuning arm, differs from 0016 in -ub |
| Q4 | UD-Q4_K_XL | 2048 | tuning arm, differs in -ub |
| Q5 | UD-Q5_K_XL | 512 | tuning arm, differs in -ub |
| Q6 | UD-Q5_K_XL | 2048 | tuning arm, differs in -ub |

Order is fixed in run_matrix.sh: Q1, Q2, then the tuning arms. Only Q1 and Q2 are rows to set beside entry 0016; Q3 to Q6 are labelled
"TUNING ARM" in their RESULT.md, table_row.json and COMPARISON.md.

## 2. Procedure per arm (run_arm.sh), same sequence as the M arms

amd-smi telemetry starts -> launch (fresh run directory, never reused) -> environment capture (tools/capture_environment.sh into the run directory) ->
wait healthy (1200 s, no retry) -> fit verdict post-load -> four timed cells (single 12k cold and warm, x4 cold and warm; seeds 0-2 cold, 0-3 warm,
seed 0 of a warm cell is the primer) -> request count (36 expected) -> aider subset60 (`--edit-format whole --tries 2 --threads 4`, 12 GB container,
cap 10,800 s, shortened to what is left of the arm's BUDGET_S after launch minus a 300 s reserve; below 600 s left the arm ends before aider, exit 32; the cap is enforced with `timeout -k 30` plus a `docker rm -f` of the cidfile container, because the image's PID-1 `bash -c` ignores the SIGTERM that `timeout` sends) with the peer check over the aider window -> fit verdict at end -> guard `--since` launch -> stop server, telemetry, container ->
summarize_arm.py writes RESULT.md and table_row.json -> ARM_STATUS.txt. run_arm.sh records `server_alive.txt` (process alive and /health code) just before and just after aider.

Budget per arm: BUDGET_S=14,400 s (M arms used 9,000 s; Qwen4's duration is unknown); the aider cap above keeps an arm inside it. The matrix needs `DEADLINE_UTC` in the environment (no default; the
owner has named none) and refuses to start when the first arm does not fit (checked at the start and again just before flashnext.service is stopped, with a 300 s stop allowance and the 600 s idle added); every launch re-checks the clock.

Time needed (an estimate from the M arms, not a measurement of Qwen4): runM1 ran from launch 23:01:36Z to stop 00:55:22Z, 1 h 54 min (matrix-20261129 runs/2026-11-29-runM1-iq2xs, start.time and the mtime of `stopping`). With the 10-minute idle
before each launch (section 5, item 4) one arm takes about 2 h 04 min, six arms about 12.5 h after the flashnext.service stop. Daytime hours hold about three of them. The owner's approval was for daytime running, which is not a deadline: **DEADLINE_UTC has to be
named by the owner before GO.** Q1 and Q2 (the comparable arms) run first. When the clock rule refuses a launch (launcher rc 19, arm rc 30) the matrix ends, restores the service, and arms.tsv lists the arms never started as `not-run`;
compare.py then shows them UNVERIFIED (no run directory). Nothing waits for, or invents, a deadline.

## 3. Gates, stop conditions and fail-closed behaviour

- run_matrix.sh does not stop flashnext.service unless ALL hold: DEADLINE_UTC set and first arm fits; download.log ends with `EXIT=0` and no `hf download`
  runs; every .gguf of both quants is on disk, equals the Hugging Face tree listing and matches its LFS sha256 (4 shards, VERIFY.md); the file `GO` exists.
- After the stop, EVERY exit path (normal, abort, `set -u` error, INT/TERM/HUP) runs restore: stop test servers and containers, honour the 900 s start gap,
  `reset-failed` + `systemctl start flashnext.service`, poll localhost:8400/health (up to 30 min), write RESTORE_STATUS (OK or FAILED, exit 41). SIGKILL cannot
  be trapped: RESTORE_STATUS then still says PENDING and the operator restores by hand. flashnext.service has StartLimitBurst=3 per 3600 s; restore calls reset-failed first.
- An arm that fails, is interrupted or is partial never reads as a pass: ARM_STATUS is PASS only when summarize_arm.py exits 0 (every verdict PASS); otherwise
  FAIL, UNVERIFIED, ABORTED or INCOMPLETE (signal or crash). Arm exit codes: 30 launch refused, 31 not healthy, 32 a cell failed, 33 guard/kernel problem
  (the matrix stops), 34 ran to the end with a FAIL or UNVERIFIED check, 35 signal. The matrix continues only after rc 34, never retries an arm, stops after a
  failed first arm, and ends exit 40 unless all six arms PASS.
- Hard stops: kernel event (guard), MemAvailable < 6 GiB, thermal margin < 15 C, a missing guard baseline or boot mismatch, DeviceLost lines. They act BEFORE every cell seed (cells_fn.sh guard, exit 22 ends the arm) and at the END of an arm (guard `--since` launch, exit 33, matrix stops).
  DURING aider (up to 10,800 s) nothing reacts live: sampler_fn.sh records a guard trip in kernel_events.txt every 30 s and the arm then ends 33 afterwards; the exposure is bounded by the aider cap. A live watchdog that kills the run and copies the devcoredump is a design question for the owner (not built).
- Deadline watchdog (plan section 6, stop any run in progress at the deadline): run_matrix.sh runs every arm under `timeout -k 240 <DEADLINE_UTC - now - 840 s>` (240 s kill delay + 600 s kept for restore()), so a hung step (rocminfo, docker, summarize) cannot keep flashnext.service down past the deadline; an arm stopped that way ends rc 124/137, the matrix ends exit 40 and restore() runs. An arm for which fewer than 60 s remain is not started. Per-step timeouts inside run_arm.sh were not added (the arm-level bound covers them).
- A server that dies or stops answering never passes: summarize_arm.py FAILs the Server verdict when server_alive.txt shows the process gone or /health not 200 before or after aider, when a sampler sample after the load has health != 200,
  when the sampler stops before aider ends or saw the process gone before the arm stopped it, or when server.log holds GGML_ASSERT, a segmentation fault or an abort (benchmark.py itself keeps going on connection errors and exits 0).
- run_matrix.sh refuses (service untouched) when a run directory of any arm already exists (a same-day rerun), because run_arm.sh never reuses one and would exit 30 only after the service was stopped.
- `touch STOP` ends the matrix between arms (and while waiting for the download).

## 4. What is recorded per arm (run directory under runs/)

server_alive.txt and aider_cap_s.txt (run_arm.sh), invariants.txt (launch line, binary sha256, llama.cpp commit, shard sha256, device list, /props check), cmdline.txt, server.log, sampler.log (30 s: health, VRAM, GTT,
MemAvailable, guard, peer check), kernel_events.txt, cells/ (per-seed client rows, bench_rc.txt, sent_requests.log, guard_runs.txt), fit_verdict_postload/end,
count_requests.out, peers_check.out, aider/ (command.txt, stats.txt, run/), amdsmi.csv, environment.md, guard_end.txt, ARM_STATUS.txt, RESULT.md, table_row.json.
RESULT.md names the source file of every figure and writes UNVERIFIED (exit 3) or FAIL (exit 1) for anything missing, unparseable, incomplete or off-protocol.
compare.py then writes COMPARISON.md (new rows beside the four 0016 rows copied from the findings table with their entry citation). Writing the field-research entry
is a separate step after the runs.

Table columns and definitions (summarize_arm.py, proven on the raw data of the four 0016 M runs, tests/test_published_rows.sh, 28 of 28 figure comparisons equal the published rows):
decode t/s = median decode_tps of the 12k cold single-stream calls; first token s = median ttft_s of the same; warm 4-stream aggregate = median over the measured
warm x4 calls (seeds 1-3) of the call's aggregate t/s; warm 1-stream TTFT = median ttft_s over seeds 1-3; mean warm multi-stream TTFT = per measured call the mean of the 4
streams' ttft_s, then the median over the calls; aider = passed within 2 tries of finished (plus first try and malformed); the aider figure is UNVERIFIED when error_outputs > 1 or exhausted_context_windows > 0 (the four M arms had at most 1 and 0), and FAIL when the run outlasts its cap. Warm rows count only with cache_n > 0 and a prompt reuse of at least 85 % (cache_n / (cache_n + prompt_n); the 0016 M rows reused 11,040 of about 12,070 tokens, lowest 91.5 % over 60 rows), else the warm figures are UNVERIFIED; the primer
seed 0 never counts; rounding half up (0.01 s, 0.01 t/s, 0.1 t/s aggregate).

Telemetry: `amd-smi monitor -p -t -u -m -v -w 5 --csv > amdsmi.csv`, started before the launch. The exact command of the matrix-20261129 files was never recorded; this is
RECONSTRUCTED from their header (columns of -p -t -u -m -v, the "'CTRL' + 'C' to stop watching output:" first line of a stdout redirect), the 5 s interval in their RESULT.md
and the line `amd-smi monitor -p -t -u -m -v -w 2 --csv` of <recovery-notes>/HANG_INVESTIGATION_PLAN.md. If amd-smi fails, Telemetry is UNVERIFIED, not guessed.

## 5. Deviations from entry 0016's M runs (recorded, not hidden)

Verified by tests/test_launcher_cmdline.sh (the launcher's `--dry-run` line for all six arms against matrix-20261129 runM1 cmdline.txt, only external seams stubbed):
the Q1 and Q2 server command lines are IDENTICAL to runM1's except the `-m` file and `--alias`; Q3 to Q6 differ from it in `-ub` only (1024 -> 512 or 2048). The binary
(sha256 8f88bf1e...), llama.cpp commit 6ef57cca and the GPU performance level (`auto`, read from sysfs) equal what runM2 recorded (checked 2026-12-06).

Remaining differences, none removable by this harness:

1. Model: Qwen4-35B-A3B (qwen4exp, 2-shard UD-Q4_K_XL / UD-Q5_K_XL files) against Flash-Next 2-bit and IQ3_XXS files; alias and aider model-settings alias differ.
   The Flash-Next flags `--lazy-mode on --load-mode none --spec-type none` are kept (apples to apples); that they suit qwen4exp is untested. If the build refuses one,
   the arm aborts (exit 31) and nothing retries. The build's libllama.so does contain the string `qwen4exp`; that is not a load test.
2. GPU ECC and VRAM: this boot (since 2026-11-30 18:32 UTC) runs `amdgpu.ras_enable=0`: ECC off, 32,752 MiB per card (sysfs mem_info_vram_total 34,342,961,152 B).
   The 0016 M runs had ECC on and 30,704 MiB per card (results.jsonl field ecc, fit verdict limit). More free memory can change what fits and possibly speed.
   fit_verdict.py (copied unchanged, outside this job's scope) still tests against 30,704 MiB: stricter than the cards now are; see design questions.
3. Boot, kernel, driver: kernel 6.8.0-151-generic equals the M runs' kernel (RESULT.md of runM2) but the boot differs: the M runs were on the earlier boot, after three GPU hangs and a
   driver reload at 21:04Z; the kernel journal of this boot (searched for timeout, lockup, gpu reset on 2026-12-06) holds no ring-timeout or GPU-reset line. amdgpu 7.1.9.31600000 / ROCm 10.1.0 / amd-smi 27.1.0 now; the M runs captured no driver version at run time
   (their environment.md says "Not captured at run time"), so equality of driver is UNVERIFIED. amdgpu.lockup_timeout=2000,10000,2000,2000 equals.
4. Spacing and thermal state: each M arm started 10.4, 10.2 and 10.2 minutes after the previous one's server stopped (matrix-20261129 start.time against the mtime of the previous `stopping`). run_matrix.sh now waits until 600 s after the
   previous arm's stop.time before each launch (arm 1: after flashnext.service stopped; the full 600 s if an arm left no stop.time), besides the 900 s start gap measured from the previous LAUNCH (910 s, which an arm of hours always satisfies).
   Remaining difference: the first load of each quant reads from disk (page cache); the idle before the M arms' first launch was not checked.
5. Aider command: the M1 command plus `--cidfile` (so the container id is known for the peer check and cleanup); same image, mounts, 12 GB limit, 10,800 s cap; model settings
   file model-settings-qwen4.yml is a copy of the 0016 entries with the Qwen4 aliases (verified by tests/test_run_arm.sh test 10 against runM1's command.txt).
6. Telemetry command reconstructed and started before launch (section 4); environment.md captured at run time (the 0016 M2 one was not).
7. The launcher has no default deadline (matrix-20261129's was hard-coded for 2026-12-01 13:30 UTC); the clock rule uses DEADLINE_UTC from the environment.
8. Run-to-run variance is unknown: every configuration is one run on one server instance, as in 0016.

## 6. Tests (tests/run_all.sh, no GPU, no server, no network)

bash -n and a Python syntax check of every script; the seven copied scripts byte-identical to matrix-20261129; test_summarize.sh (synthetic arms, every input removed one at a time
must give UNVERIFIED and a non-zero exit), test_published_rows.sh (the four 0016 rows reproduced from raw data), test_compare.sh, test_launcher_cmdline.sh, test_run_arm.sh (stubs for
launcher, wait, cells, docker, amd-smi, guard; failure and INT/TERM/HUP paths), test_run_matrix.sh (every gate, the restore on every exit path), test_mutations.sh (twenty-nine deliberate
defects in scratch copies, each must make its test fail). The server-death cases (process killed during aider, /health 000, late health != 200, sampler cut short, GGML_ASSERT/segfault in server.log), the aider cap, the
command-line check of compare.py, the run-directory gate and the idle wait each have a test and a mutant. Results: tests/RESULTS.txt. shellcheck is not installed on this host: not run.
