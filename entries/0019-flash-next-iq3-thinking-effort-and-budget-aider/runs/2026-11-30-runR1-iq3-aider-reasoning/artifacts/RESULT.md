# Run R1: UD-IQ3_XXS aider subset60 with REASONING=on (repeat of M2 with thinking) -- INVALID-TIMEOUT (stop rule 3)

## Validity label: INVALID-TIMEOUT
Stopped by the operator at 2026-11-30T22:54:52Z (aider container `docker stop`, SIGKILL after the 20 s grace; aider exit 137, WALL_SECONDS=4903). Only 3 of 60 exercises finished. Aider's own `--stats` never ran (container killed), so there is no aider stats.txt; counts below are recounted from the per-exercise `.aider.results.json` files.
Stop rule met: rule 3, no exercise finished for 45 minutes. Last finish 22:02:51Z (python/hangman); the 45 min point was 22:47:51Z; my poll noticed it at about 22:53Z and I stopped at 22:54:52Z (about 7 min late, my polling granularity). Rule 1 could not be evaluated (only 3 exercises finished). Rule 2 never applied (under 20 finished). Rule 4 not reached (aider ran 81 min).

## Conditions (launch env, cmdline.txt, invariants.txt)
Launch 2026-11-30T21:31:32Z pid 70662 (gap from LAST_START 21:16:19Z = 913 s), healthy after 96.3 s, props check OK (n_ctx_per_slot 49152, 4 slots, alias local-flash-next-iq3-vulkan, temperature 0).
Env: MODEL_DIR=<models>/UD-IQ3_XXS MODEL_FILE=Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf ALIAS=local-flash-next-iq3-vulkan CTX=196608 KV_UNIFIED=0 SAMPLING=matrix REASONING=on BUDGET_S=30000 GGML_VK_VISIBLE_DEVICES=0,1 (BATCH 4096 / UBATCH 1024 defaults, as M2).
Command line: identical to M2's except `--reasoning on --reasoning-budget -1 --reasoning-format deepseek` in place of `--reasoning off --reasoning-budget 0 --reasoning-format none` (diff of cmdline.txt, R1 vs M2).
Aider: run via <field-research>/method/run_aider.sh, same settings file model-settings-0016.yml, same subset60, `--edit-format whole --tries 2 --threads 4`; aider/command.txt is identical to M2's apart from the results folder (diffed).
Unavoidable differences from M2 besides the reasoning flags: ECC off (32,752 MiB per card vs 30,704), a different boot (c4cf6b77... vs 97e66d67...), amdgpu compute lockup timeout 10 s from the boot line (2000,10000,2000,2000 as before), M2 followed GPU hangs on its boot, this run did not.
Aider start 2026-11-30T21:33:29Z (aider_start_line 312), stop 22:54:52Z. Server SIGTERM 22:56:13Z (stop.time).

## Pre-aider gate: PASS
a. server.log:279 `chat template, thinking = 1`.
b. resp1.json (req1.json): finish_reason stop, non-empty `reasoning_content` (starts "We need answer user: ..."), `content` is only the code (def is_palindrome...), no thinking text.
Template reasoning-effort line, server.log:263: `Reasoning effort is set to xhigh. Please think carefully through the task, validate key assumptions, consider plausible alternatives, and prioritize correctness, consistency, and clarity in the final answer.` (not changed).

## Aider results (recounted from the 3 results files)
test_cases finished: 3 of 60 (not 60). Pass within two tries 3/3, first try 2/3 (rust/word-count first try, go/food-chain first try, python/hangman second try). Malformed 0, error_outputs 0, syntax errors 0, lazy comments 0, exhausted context windows 0, test_timeouts 0 (all three files). Prompt tokens (finished 3) 6,786, completion tokens (finished 3) 20,547. Seconds per case (finished 3): 934 / 147 / 662 s (mean 581). Wall 4,903 s. Aider's 60-case stats: not produced.
Per-exercise: rust/word-count dur 934 s pass t1 (1 timeout); go/food-chain 147 s pass t1 (0); python/hangman 662 s fail then pass t2 (0).

## Timeouts (server.log "stop: cancel task" plus the following slot release; requests are re-sent by aider after each timeout with the identical prompt)
Requests seen by the server in the aider window: 40 (`count_requests`-style count of `new prompt,` lines; 8 completed, 32 cancelled). 4 of the 32 cancellations were caused by my stop at 22:55:11-12Z (tasks 79917 592 s, 81053 531 s, 88435, 89420); the other 28 are 600 s client timeouts (wall 566-601 s; task 32216 566 s was queued about 34 s before it got a slot).
Timed-out requests by prompt-size chain: 1323 tokens x8, 2001 x7, 2258 x6, 1244 x5, 1332 x1, 1280 x1 = 28. Aider printed only 7 "Retrying in 0.2/0.5 seconds" messages in its stdout (the stdout is not a complete count).
Exercises affected (attribution from chat-history start times and prompt sizes, partly inferred, so UNVERIFIED in detail):
- rust/word-count: 1 timeout (1280-token request, retry completed in 332 s), FINISHED, PASS.
- java/palindrome-products: stuck on its first request, 8 timeouts, never finished.
- cpp/allergies: 1 timeout on the first request (1332), then stuck on the 2258-token second request, 6 timeouts, never finished.
- cpp/queen-attack: first answer fine, stuck on the 2001-token second try, 7 timeouts, never finished.
- rust/decimal (started 22:02:51Z): stuck on the 1244-token request, 5 timeouts, never finished.
Because temperature is 0, each retry of the same prompt regenerated a thinking run of about 11,000 tokens (10,520-11,286 completion tokens at about 18.7 t/s) and timed out again. Whether those runs were a repetition loop or very long legitimate thinking is UNVERIFIED (streaming is off, the text of cancelled replies was not kept).
Slot freed evidence: server.log `W srv stop: cancel task, id_task = 118` / `120` / `122` at 12m10.742s is followed by `release: id 0|1|2 ... stop processing` at 12m10.744-.784s and new tasks 11192/11193/11195 started on the freed slots within 0.2 s; the same pattern holds for every cancellation, and at the end `all slots are idle`.
Two scores: (1) all 60 as aider counts them: 3/60 passed within two tries (2/60 first try), 57 not run or unfinished (not a valid pass rate). (2) Exercises with no timed-out request among those finished: 2 of 2 pass (food-chain, hangman); excluded because of a timeout: 1 (word-count, pass).

## Per-request distribution (requests_parsed.json from server.log)
Completed requests (n=8): completion tokens min 403 / median 2,158 / p90 6,056 / max 10,204; wall s min 25.4 / median 119.9 / p90 332.4 / max 549.4.
All 40 requests including cancelled ones (generated tokens at cancel): completion tokens min 403 / median 11,042 / p90 11,246 / max 11,286; wall s min 25.4 / median 600.4 / p90 601.0 / max 601.1.
finish_reason length / slot window (49,152) filled: 0 (no truncated=1 release; max n_tokens at release 13,328). No replies hit a token cap (no -n).

## Throughput, hardware
Aggregate generated tokens 362,103 over 4,883 s = 74.2 t/s; per-stream decode about 18.7-19.1 t/s with 4 streams busy (server.log tg_3s; M2 warm x4 cell 17.6 per stream, 52.2 aggregate).
Peak VRAM (sampler.log) 28,657 / 29,156 MiB, GTT 1,060 / 19 MiB (limit per card 32,752). Fit verdict `fits` (28,490.91 / 28,987.87 MiB, no `failed to fit`). amd-smi peak hotspot 68 / 63 C, memory 52 / 54 C, power 250 W. Min MemAvailable 37.3 GiB.
Kernel: kernel_events.txt empty, journal since 21:30Z 0 ring / DeviceLost / ERROR / reset lines, server.log 0 DeviceLost/ERROR. Guard before: `guard mem=39G margin=64.0C` (rc 0); guard at end (before server stop, `--since` launch): `guard mem=38G margin=52.0C` rc 0. Peer contamination: 165/165 samples OK in the aider window. Request count vs a harness-sent count: UNVERIFIED (aider sends its own, no harness count exists; 40 requests seen, 8+32).

## Side-by-side with M2 (M2 RESULT.md, aider/stats.txt)
| | M2 (reasoning off) | R1 (reasoning on) |
|---|---|---|
| test_cases | 60 | 3 finished (INVALID) |
| pass within 2 tries | 46 / 60 | 3 / 3 finished |
| pass first try | 23 / 60 | 2 / 3 finished |
| prompt tokens | 901,137 | 6,786 (finished 3) |
| completion tokens | 203,985 | 20,547 (finished 3); server generated 362,103 incl. cancelled |
| seconds per case | 391.9 | 581 mean of 3 finished (not comparable) |
| wall | 6,133 s | 4,903 s, stopped |
| timeouts | none recorded | 28 |
| per-stream decode | 17.6 t/s (x4 warm cell) | about 18.7 t/s |

## Stop and end state
Aider container stopped 22:54:52Z (`docker ps` empty); amd-smi killed; guard rc 0 before the server stop; server SIGTERM 22:56:13Z (stopping file touched); no llama-server process, port 8401 closed, VRAM 17,186,816 bytes on both cards (idle baseline), no container.
Scratch/derived files: requests_parsed.json, aider_stdout.snapshot.txt, stop_decision.time.
