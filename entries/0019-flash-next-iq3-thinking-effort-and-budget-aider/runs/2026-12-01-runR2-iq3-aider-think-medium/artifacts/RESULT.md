# Run R2: UD-IQ3_XXS aider subset60, thinking ON, reasoning effort medium, temp 0.7 / top_p 0.8 / top_k 20 / min_p 0

## Validity label: VALID-WITH-TIMEOUTS
60 of 60 exercises finished. 20 requests hit the 600 s client limit (20 of 287 requests seen by the server = 7.0 %), all in 2 exercises (java/rational-numbers 16, rust/forth 4), both of which failed. No stop rule was met: rule 1 (3 of the first 10 finished had a timeout) no, the two affected exercises finished 59th and 60th (rust/forth 07:49Z, rational-numbers 09:02Z); rule 2 (>10 % once 20 finished) no, 3 of ~100 requests when the 20th finished, 7.0 % at the end; rule 3 (45 min without a finish) no, longest gap between finishes 33.4 min; rule 4 no. Rule 2's ratio is not exceeded but one exercise (rational-numbers) held a slot for 10,155 s (aider kept re-sending the same 4,603-token prompt 16 times).

## Window and conditions
Launch 2026-12-01T06:06:46Z (gap from LAST_START 05:51:24Z = 922 s), healthy 06:07:53Z (66.1 s), props OK (n_ctx_per_slot 49152, 4 slots, alias local-flash-next-iq3-vulkan, temperature 0.7, top_p 0.8, top_k 20). Aider start 06:08:29Z, aider end about 09:03:06Z (WALL_SECONDS=10477, EXIT=0). Stop: SIGTERM server 09:11:12Z. Env: CTX=196608 KV_UNIFIED=0 SAMPLING=matrix REASONING=on REASONING_EFFORT=medium SAMP_TEMP=0.7 SAMP_TOP_P=0.8 SAMP_TOP_K=20 SAMP_MIN_P=0 BUDGET_S=18000 (BATCH 4096 / UBATCH 1024 defaults). Command line adds `--chat-template-kwargs {"reasoning_effort":"medium"} ... --reasoning-format deepseek --temp 0.7 --top-p 0.8 --top-k 20 --min-p 0`. Aider via run_aider.sh with SETTINGS_FILE=<harness>/model-settings-thinking.yml (mounted as /cfg/model-settings.yml, aider/command.txt), same subset60, --edit-format whole --tries 2 --threads 4, image aider-benchmark.

## Pre-aider gate: PASS (a-e)
a. server.log:277 `chat template, thinking = 1`.
b. every variable appears 2x in invariants.txt (alias= and launch_env: lines) and in cmdline.txt / the live /proc cmdline with the intended value.
c. gate_c_resp.json: prompt_tokens 1294 (allergies prompt, max_tokens 1, no chat_template_kwargs in the request).
d. gate_d_resp.json: finish stop, reasoning_content 692 chars, content code only, no think tags; server log sampler line shows temp 0.700 top_k 20 top_p 0.800 min_p 0.000.
e. first aider request (task 682, 1,438 tokens) and the following ones show the same sampler line (temp 0.700, top_p 0.800, top_k 20, min_p 0.000), so aider sent no temperature.

## Aider figures (stats.txt, recounted from the 60 .aider.results.json)
- passed within two tries 47 / 60 (78.3 %); first try 25 / 60.
- malformed responses 0, error_outputs 6 (5 rational-numbers, 1 rust/forth, all timeout-related), syntax errors 0, lazy comments 0, exhausted context windows 0, test_timeouts 0.
- prompt tokens 591,626, completion tokens 252,569 (aider counts; the server generated 521,362 including cancelled replies).
- seconds per case 555.5 (mean); wall 10,477 s.

## Timeouts
- 20 requests at 600 s (wall 576-605 s). 16 are the identical 4,603-token prompt of java/rational-numbers (first at 06:17Z, then every ~10 min until the exercise ended 09:02Z; 11 of the 20 timed-out replies had passed 9,000 generated tokens, max 20,389). 4 are the 6,016-token prompt of rust/forth. Attribution is by time-window overlap against per-exercise start/end plus the repeated identical prompt size (attribution of the 6,016 chain to rust/forth is inferred, not logged by name).
- Both affected exercises failed (rational-numbers 0/2 tries, forth 0/2); M2 also failed both.
- Pass count over the 58 exercises with no timed-out request: 47 of 58 (25 first try); 2 excluded. M2 on the same 58: 46.

## Per-request distribution (server.log, aider window, 287 requests)
- Completed (267): completion tokens min 330 / median 608 / p90 2,447 / max 10,122; wall s min 15 / median 47 / p90 175 / max 513.
- All 287 incl. cancelled (tokens generated at cancel): tokens min 330 / median 643 / p90 4,832 / max 20,389; wall min 15 / median 51 / p90 349 / max 605.
- Over 9,000 tokens: 12 (1 completed, 11 cancelled); over 540 s: 20 (all cancelled); finish_reason length / truncated=1: 0 (max slot n_tokens 24,992 of 49,152).
- Note: diagnosis runs T0/T1 had a longest reply of 3,459 tokens; here 11 requests ran far beyond that, so the diagnosis did not hold for two prompts (rational-numbers, forth) over a 3 h run.

## Throughput and health
- Aggregate 521,362 generated tokens / 10,465 s = 49.8 t/s (includes cancelled). Per-stream decode median 18.75 t/s (tg_3s, 9,550 samples); per-request mean decode median 16.8 t/s.
- Peak VRAM 28,678 / 29,178 MiB, GTT 1,060 / 19 MiB (limit 32,752). amd-smi peak hotspot 68 / 66 C, memory 52 / 54 C, power 252 W. Min MemAvailable 35.8 GiB.
- Kernel: kernel_events.txt empty; journal since 06:06Z 0 ring/reset/timeout/DeviceLost lines; server.log 0 DeviceLost / *ERROR*. Guard before `guard mem=39G margin=64.0C` rc 0; guard at end (before server stop) `guard mem=37G margin=68.0C` rc 0. Sampler: 366 of 368 samples peer_check OK (the other sample was not examined: UNVERIFIED).

## Side by side (values from each run's own files)
| | M2 (thinking off, temp 0) | R1 (thinking on, xhigh, temp 0) | R2 (thinking on, medium, 0.7/0.8/20/0) |
|---|---|---|---|
| validity | valid | INVALID-TIMEOUT (3 of 60) | VALID-WITH-TIMEOUTS (60) |
| pass within 2 tries | 46 / 60 | 3 / 3 finished | 47 / 60 |
| pass first try | 23 / 60 | 2 / 3 finished | 25 / 60 |
| prompt tokens | 901,137 | 6,786 (3 cases) | 591,626 |
| completion tokens | 203,985 | 20,547 (3 cases) | 252,569 |
| seconds per case | 391.9 | 581 (3 cases) | 555.5 |
| wall | 6,133 s | 4,903 s (stopped) | 10,477 s |
| timeouts | 0 recorded | 28 | 20 |
Differences from M2 besides thinking: sampler (M2 temperature 0; R2 0.7/0.8/20/0), reasoning effort medium plus --reasoning-format deepseek, ECC off (32,752 vs 30,704 MiB per card), a different boot, M2 followed GPU hangs on its boot and R2 did not. Prompt tokens are lower in R2 mostly because rational-numbers and forth ran a few long requests instead of many tries, and because thinking carries less history.

## Outcome changes versus M2 (60 exercises, same names)
- Passed here, failed in M2 (5): java/connect, python/bowling, python/pov, rust/decimal, rust/react.
- Failed here, passed in M2 (4): go/react, java/palindrome-products, javascript/wordy, rust/bowling.
- Net +1. With temperature 0.7 a single-run difference of this size is within run-to-run noise (E0009 recorded 6 passes between two runs of the same configuration).
- Failed in R2 (13): cpp/circular-buffer, go/hexadecimal, go/poker, go/react, go/robot-simulator, java/hangman, java/palindrome-products, java/rational-numbers, java/sgf-parsing, javascript/wordy, python/forth, rust/bowling, rust/forth.

## End state
Aider container exited by itself (`docker ps` empty, no stop needed); amd-smi killed; sampler ended after `stopping`; server SIGTERM 09:11:12Z, no llama-server process, port 8401 closed, VRAM 17,186,816 bytes on both cards (idle baseline). UNVERIFIED: request-to-exercise attribution of timeouts (inferred from timing and prompt size); the count of requests vs a harness-sent count (no such count exists during aider); the exact aider end time (derived from start + WALL_SECONDS). Derived files: requests_parsed.json, gate_*.json, gate_e.txt.
