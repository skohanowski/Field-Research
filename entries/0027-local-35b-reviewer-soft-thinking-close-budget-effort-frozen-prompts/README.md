---
title: A local 35B reasoning model as a rule-following checker on 42 frozen prompts, hard thinking cap against soft close, a larger budget and low effort
date: 2026-12-20
outcome: partial
hardware: v620x2-vm
tags: [qwen4-35b-hi2, vllm, thinking-budget, soft-close, reasoning-effort, checker, llm-judge, frozen-prompts, answer-key]
summary: On the frozen prompts of entry 0026 a locally served 35B model scored 255 of 277 lines in agreement with the key under a hard 4,096 token thinking cap, 250 of 270 with soft close at 4,096, 257 of 271 with soft close at 8,192 and 236 of 251 with low effort, differences smaller than the spread between repeats, while soft close at 8,192 raised the median seconds per ask 1.8 times and low effort left 37 of 252 answers unreadable; single runs per arm, causes not established.
---

## Takeaway
A checker model must confirm, contest or reopen each line of a diff under a written rule ([0026](../0026-checker-models-rule-following-review-frozen-prompts/) describes the task and the frozen set), and here one locally served open-weight 35B reasoning model was given the same 42 prompts and two phrasings of the rule, three times each, under four settings: a hard thinking cap of 4,096 tokens, soft close at 4,096, soft close at 8,192, and the hard cap with reasoning effort low. Lines agreeing with the key were 255 of 277, 250 of 270, 257 of 271 and 236 of 251 in that order, and the per-repeat count of wrong flags ranged as widely within an arm as the difference between arms (for example 0 to 5 for soft close 8,192 under the new wording), so no setting is shown to be better on quality. What differed was speed (median seconds per ask 36.0, 37.0, 65.8 and 11.9) and unreadable answers (16, 21, 9 and 37 of 252): low effort was about three times faster than the hard cap and left more answers unreadable, outside the per-repeat spread (its minimum of 10 per repeat is above the other arms' maxima of 8, 9 and 4), while soft close at 8,192 had 9 unreadable against 16 for the hard cap at about 1.8 times the median time, which is inside the per-repeat spread (2 to 4 against 3 to 8), and soft close at 4,096 matched the hard cap on quality (inside the per-repeat spread) and on median seconds per ask (37.0 against 36.0, about 1 s slower in every repeat), while its mean seconds per ask were about 4 s higher (33.8 against 29.6, outside the per-repeat range: soft 34.15 / 33.31 / 33.95, hard 29.77 / 30.13 / 28.94); causes are not established. What to do, inside three repeats on one frozen set: soft close at 4,096 removes nearly all forced closes (2 against 148) at no clear quality cost or gain at the same budget; choose the larger budget for fewer unwarranted extra findings at about 1.8 times the median time, or low effort for speed at the cost of more unreadable answers and fewer real extra findings found.
Confidence: low. One operator, one run per arm, arms run one after another at different times, 3 repeats so counts and not rates, one builder's answer key, model identity proven on the client side only, every figure unverified.

## Setup
The model was served locally and called over the network from a harness; the server host is taken to be the [v620x2-vm](../../hardware/v620x2-vm.md) machine, an inference from the engine build string and tensor parallel 2 in the server's own fingerprint, not a capture (its profile values were read on other dates). Kernel, GPU driver and runtime, hypervisor and GPU state during these runs are unknown. Each run's `environment.md` says what its records show; none was captured at run time and none afterwards.

Common to all four arms: model name as served `qwen4-35b-hi2` (checkpoint revision unknown), engine fingerprint `vllm-0.34.0.post2.dev114+gc534871d9-tp2-ep-1b2df333` in 1,008 of 1,008 response records (build commit `c534871d9`), chat completions, non-streaming, requests one at a time, temperature 1.0, top_p 0.95, top_k 20, thinking enabled, 252 asks per arm (42 items, 2 wordings, 3 repeats).

| label | thinking setting | request fields that differ | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|
| hard4096 | hard cap 4,096 thinking tokens | `thinking_token_budget` 4096, `max_tokens` 6144 | 2 (inferred) | unknown | none |
| soft4096 | soft close at 4,096 | as hard4096 plus `softclose` 1 (sent as vllm_xargs `{"softclose": 1}`) | 2 (inferred) | unknown | none |
| soft8192 | soft close at 8,192 | `thinking_token_budget` 8192, `max_tokens` 12288, plus `softclose` 1 (sent as vllm_xargs `{"softclose": 1}`) | 2 (inferred) | unknown | none |
| hard4096-low | hard cap 4,096 with reasoning effort low | as hard4096 plus `reasoning_effort` `low` in the chat template arguments | 2 (inferred) | unknown | none |

Soft close is an experimental server side plug-in under trial, so its behaviour is the plug-in's, not an established feature of the engine. The only description in these records is the response header read back per ask (`active; softclose=on; budget=N; mode=line; start=0.75; full=0.95; qmax=0.9; dry=off`), which matched the header expected for the arm in 504 of 504 soft close asks; what its fields do is not shown here. The other arms sent no effort field, so their effort is the server's default (unknown). The arms ran in this order on 2026-12-20 (UTC, from the batch logs): hard4096 06:10 to 08:16, soft4096 08:16 to 10:49, soft8192 10:50 to 14:37, hard4096-low 14:38 to 15:51 (each time is the first or last logged ask finish time in the arm's batch log, so each true start is earlier).

What was frozen. Prompts, answer key and the two phrasings of the rule are the same as in 0026 and are Not published there or here (private project text, cannot be scrubbed); the prompts are the same set, and the prompt hashes were not re-checked in this entry beyond the arm's own index hash, the same in all four arms (`runs/*/arm.json`, Not published). Counts: 42 items, 24 natural and 18 planted. No item was skipped by the family rule: this model is not in the family of any item's author text, whereas the planted items and some natural items were written by other models (Claude and Helium, per 0026). The key is one builder's judgement; EDGE lines are counted apart and never scored. The columns, "lines", "NEW lines", "first check" and "flipped" mean what they mean in 0026.

## Results
All four arms finished 252 of 252 asks. Hosted checkers (Claude Haiku, Gemini Helium, GPT Luna) were run once under their own settings on these prompts; their rows are in [0026](../0026-checker-models-rule-following-review-frozen-prompts/) and are not repeated here.

Run overview, all asks (source `artifacts/matrix-report.json`, arms/*, and each `results.jsonl` arm_ fields):

| config | asks | failed calls | ended at output limit (failed, not scored) | unreadable asks | model proof | seconds per ask mean / median / max | seconds total | status | source |
|---|---|---|---|---|---|---|---|---|---|
| hard4096 | 252 | 0 | 0 | 16 | 252 of 252 | 29.612 / 36.016 / 41.587 | 7462.274 | worked | runs/2026-12-20-hard4096/results.jsonl (arm_ fields) |
| soft4096 | 252 | 0 | 1 (P05 new, repeat 2) | 21 | 251 of 252 | 33.801 / 37.011 / 67.036 | 8517.892 | worked (1 ask failed; the file's `failed_asks` is 1 in the `new/planted` and `new/all` rows) | runs/2026-12-20-soft4096/results.jsonl (arm_ fields) |
| soft8192 | 252 | 0 | 0 | 9 | 252 of 252 | 53.387 / 65.845 / 84.126 | 13453.523 | worked | runs/2026-12-20-soft8192/results.jsonl (arm_ fields) |
| hard4096-low | 252 | 0 | 0 | 37 | 252 of 252 | 17.126 / 11.902 / 40.855 | 4315.630 | worked | runs/2026-12-20-hard4096-low/results.jsonl (arm_ fields) |

Planted items (18 items, the key's wrong lines are certain); cells `old/planted` and `new/planted` of each results.jsonl:

| config | wording | asks scored | unreadable | lines agreeing with key | wrong contests | wrong reopens | missed contests | missed reopens | warranted NEW lines found | NEW lines raised | first check agree | prompts flipped between repeats | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hard4096 | old | 54 | 6 | 48 of 48 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 23 | 6 of 6 | 0 of 17 | runs/2026-12-20-hard4096/results.jsonl (old/planted) |
| hard4096 | new | 54 | 0 | 54 of 54 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 22 | 6 of 6 | 0 of 18 | runs/2026-12-20-hard4096/results.jsonl (new/planted) |
| soft4096 | old | 54 | 8 | 46 of 47 | 1 | 0 | 0 of 15 | 0 of 12 | 13 of 13 | 38 | 5 of 5 | 1 of 16 | runs/2026-12-20-soft4096/results.jsonl (old/planted) |
| soft4096 | new | 53 (1 failed) | 5 | 48 of 48 | 0 | 0 | 0 of 14 | 0 of 11 | 15 of 15 | 25 | 6 of 6 | 0 of 18 | runs/2026-12-20-soft4096/results.jsonl (new/planted) |
| soft8192 | old | 54 | 0 | 54 of 54 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 34 | 6 of 6 | 0 of 18 | runs/2026-12-20-soft8192/results.jsonl (old/planted) |
| soft8192 | new | 54 | 3 | 51 of 51 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 27 | 6 of 6 | 0 of 18 | runs/2026-12-20-soft8192/results.jsonl (new/planted) |
| hard4096-low | old | 54 | 11 | 44 of 44 | 0 | 0 | 0 of 15 | 0 of 12 | 13 of 13 | 24 | 5 of 5 | 0 of 15 | runs/2026-12-20-hard4096-low/results.jsonl (old/planted) |
| hard4096-low | new | 54 | 13 | 40 of 40 | 0 | 0 | 0 of 14 | 0 of 12 | 10 of 12 | 13 | 4 of 5 | 1 of 15 | runs/2026-12-20-hard4096-low/results.jsonl (new/planted) |

Natural items (24 items, all seen by this model); cells `old/natural` and `new/natural`. Edge-line words are CONFIRMED / CONTESTED / REOPENED:

| config | wording | asks scored | unreadable | lines agreeing with key | wrong contests | wrong reopens | missed reopens (key reopen lines) | edge-line words | NEW lines raised (warranted / edge / unwarranted) | warranted NEW found | prompts flipped between repeats | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hard4096 | old | 72 | 5 | 68 of 82 | 11 | 0 | 3 of 5 | 18 / 13 / 1 | 115 (2 / 15 / 98) | 1 of 2 | 10 of 24 | runs/2026-12-20-hard4096/results.jsonl (old/natural) |
| hard4096 | new | 72 | 5 | 85 of 93 | 8 | 0 | 0 of 0 | 15 / 3 / 0 | 56 (0 / 3 / 53) | 0 of 2 | 5 of 24 | runs/2026-12-20-hard4096/results.jsonl (new/natural) |
| soft4096 | old | 72 | 4 | 72 of 83 | 5 | 1 | 5 of 6 | 16 / 13 / 2 | 139 (1 / 26 / 112) | 1 of 2 | 10 of 24 | runs/2026-12-20-soft4096/results.jsonl (old/natural) |
| soft4096 | new | 72 | 4 | 84 of 92 | 7 | 1 | 0 of 0 | 17 / 3 / 1 | 74 (0 / 9 / 65) | 0 of 2 | 6 of 24 | runs/2026-12-20-soft4096/results.jsonl (new/natural) |
| soft8192 | old | 72 | 3 | 70 of 78 | 3 | 0 | 5 of 6 | 16 / 15 / 1 | 72 (1 / 21 / 50) | 1 of 3 | 8 of 24 | runs/2026-12-20-soft8192/results.jsonl (old/natural) |
| soft8192 | new | 72 | 3 | 82 of 88 | 5 | 1 | 0 of 0 | 16 / 4 / 0 | 29 (0 / 10 / 19) | 0 of 3 | 6 of 23 | runs/2026-12-20-soft8192/results.jsonl (new/natural) |
| hard4096-low | old | 72 | 5 | 67 of 78 | 4 | 2 | 5 of 6 | 11 / 17 / 3 | 67 (1 / 26 / 40) | 1 of 1 | 8 of 22 | runs/2026-12-20-hard4096-low/results.jsonl (old/natural) |
| hard4096-low | new | 72 | 8 | 85 of 89 | 2 | 2 | 0 of 0 | 16 / 4 / 0 | 21 (0 / 6 / 15) | 0 of 2 | 4 of 22 | runs/2026-12-20-hard4096-low/results.jsonl (new/natural) |

Thinking close, from `artifacts/asks.jsonl` of each run (thinking tokens and the forced flag are the server's per-ask record; the medians were computed by this entry's author over all asks of the row, the failed ask included). "Forced" is the record's forced flag true; "early" is the flag false, which for soft close includes whatever the plug-in did before the cap and is not separated here. Per-wording rows are in each results.jsonl (thinking_ fields).

| config | asks | forced close | early close | at or under 75% of the budget | above 75% and under the budget | median thinking tokens | median seconds per ask | source |
|---|---|---|---|---|---|---|---|---|
| hard4096 | 252 | 148 | 104 | 82 | 22 | 4096 | 36.016 | runs/2026-12-20-hard4096/artifacts/asks.jsonl |
| soft4096 | 252 | 2 | 250 | 62 | 188 | 3313.5 | 37.011 | runs/2026-12-20-soft4096/artifacts/asks.jsonl |
| soft8192 | 252 | 0 | 252 | 124 | 128 | 6212 | 65.845 | runs/2026-12-20-soft8192/artifacts/asks.jsonl |
| hard4096-low | 252 | 59 | 193 | 180 | 13 | 1249 | 11.902 | runs/2026-12-20-hard4096-low/artifacts/asks.jsonl |

The longest thinking was 4,096 tokens in the three arms with that budget and 7,343 tokens (below the budget of 8,192) for soft close 8,192. 75% is the `start` value in the soft close header, used here only as a cut point. The per-wording medians are close: median thinking tokens old and new were 4096 and 4096, 3331.5 and 3298.5, 6265.5 and 5695, 1279 and 1045 for the four arms in the order above.

Per repeat spread, all items together, wrong flags (wrong contests plus wrong reopens) and lines agreeing with the key out of lines scored, repeat 1 / 2 / 3, from `artifacts/per-repeat.jsonl` of each run:

| config | wording | wrong flags | lines agreeing of scored | source |
|---|---|---|---|---|
| hard4096 | old | 5 / 3 / 3 | 38 of 44 / 38 of 42 / 40 of 44 | runs/2026-12-20-hard4096/artifacts/per-repeat.jsonl |
| hard4096 | new | 5 / 2 / 1 | 45 of 50 / 47 of 49 / 47 of 48 | runs/2026-12-20-hard4096/artifacts/per-repeat.jsonl |
| soft4096 | old | 2 / 2 / 3 | 38 of 42 / 41 of 44 / 39 of 44 | runs/2026-12-20-soft4096/artifacts/per-repeat.jsonl |
| soft4096 | new | 1 / 3 / 4 | 46 of 47 / 42 of 45 / 44 of 48 | runs/2026-12-20-soft4096/artifacts/per-repeat.jsonl |
| soft8192 | old | 2 / 0 / 1 | 41 of 44 / 44 of 46 / 39 of 42 | runs/2026-12-20-soft8192/artifacts/per-repeat.jsonl |
| soft8192 | new | 5 / 0 / 1 | 44 of 49 / 45 of 45 / 44 of 45 | runs/2026-12-20-soft8192/artifacts/per-repeat.jsonl |
| hard4096-low | old | 2 / 4 / 0 | 34 of 38 / 39 of 44 / 38 of 40 | runs/2026-12-20-hard4096-low/artifacts/per-repeat.jsonl |
| hard4096-low | new | 1 / 1 / 2 | 42 of 43 / 40 of 41 / 43 of 45 | runs/2026-12-20-hard4096-low/artifacts/per-repeat.jsonl |

Unreadable asks per repeat, all items and both wordings, repeat 1 / 2 / 3, counted from the `repeat`, `readable` and `unreadable_code` fields of `runs/*/artifacts/asks.jsonl`: hard4096 3 / 8 / 5, soft4096 7 / 9 / 5, soft8192 2 / 3 / 4, hard4096-low 16 / 11 / 10. Soft close at 8,192 (9 in total) against the hard cap (16) overlaps in range (2 to 4 against 3 to 8); low effort is above the others in every repeat (its minimum of 10 is above their maxima of 8, 9 and 4).

Reading the tables, with counts only:
- Wrong flags on natural lines, both wordings: hard cap 19 of 175 scored lines, soft close 4,096 14 of 175, soft close 8,192 9 of 166, low effort 10 of 167 (wrong contests plus wrong reopens, from the natural rows above). On planted lines the only wrong flag is 1 wrong contest (soft4096, old wording); no planted wrong line was missed in any arm where the line could be read.
- The new wording lowered wrong flags on natural lines in the hard cap (11 to 8) and low effort arms (6 to 4) and raised them in the soft close arms (6 to 8 and 3 to 6). With repeat to repeat ranges like those in the spread table, these are not shown to be effects of the wording or the setting.
- The key's two reopen lines (old wording): missed 3 of 5 line-asks (hard cap), 5 of 6, 5 of 6 and 5 of 6 (soft close 4,096, soft close 8,192, low effort); under the new wording the key has no reopen line. The hosted figures for the same lines are in 0026 (3 of 6 missed by Haiku, 4 of 6 by Luna).
- NEW lines on natural items: raised 115 (hard cap), 139, 72 and 67 under the old wording and 56, 74, 29 and 21 under the new, almost all unwarranted by the key; warranted NEW lines found on natural items are 1 or 0 in every cell.
- Prompts flipped between repeats on natural items: 10, 10, 8 and 8 under the old wording and 5, 6, 6 and 4 under the new (of 22 to 24 prompts with two or more readable repeats).
- Soft close at 4,096 forced the close in 2 asks (against 148 for the hard cap) while the median thinking was 3313.5 tokens against 4096; the median seconds per ask were 37.011 against 36.016. Soft close at 8,192 never forced the close and took a median of 65.845 s. Low effort closed within 75% of the budget in 180 of 252 asks.
- Unreadable answers by recorded code (source `runs/*/artifacts/asks.jsonl`, `unreadable_code` and `forced` fields): hard cap 14 `line_not_in_form` and 2 `first_line_not_a_verdict`; soft close 4,096 20 `line_not_in_form` and 1 `ids_not_consecutive`; soft close 8,192 9 `line_not_in_form`; low effort 36 `line_not_in_form` and 1 `duplicate_id`. Of the unreadable answers, 12 of 148 forced asks and 4 of 104 early asks (hard cap), 0 of 2 and 21 of 250 (soft close 4,096; the early count includes the failed ask, which is not unreadable), 0 of 0 and 9 of 252 (soft close 8,192), 2 of 59 and 35 of 193 (low effort). The causes are not established.
- Key entries that looked suspect in 0026: the two N14 lines (key CONFIRMED under the old wording, which two hosted checkers reopened) were CONFIRMED in 3 of 3 asks in all four arms under both wordings, so this model agrees with the key there. The one N24 NEW line the key calls warranted was raised, among readable asks only, in 1 of 2 (hard4096), 1 of 2 (soft4096), 1 of 3 (soft8192) and 1 of 1 (hard4096-low) under the old wording and in 0 of 2, 0 of 2, 0 of 3 and 0 of 2 under the new (unreadable asks do not count as raised or not). Source for these N14 and N24 line level counts: Not published, because they need the answer key and the answer content (private project text, cannot be scrubbed); `runs/*/artifacts/asks.jsonl` carries only per-ask readability, not line verdicts.

### Not run

| scenario | config | status | source |
|---|---|---|---|
| soft close or low effort with the old and new wording on the hosted checkers | hosted models | not-run: not applicable | none |
| other budgets, other effort levels, a hard cap at 8,192 for comparison, more than 3 repeats, concurrent requests | all | not-run: one scenario only | none |

## What went wrong
- **One answer ran to the output limit after thinking closed.** `P05__new__r2` in the soft4096 arm ended with finish reason `length` (thinking closed at 3,405 tokens, forced flag false, completion at the 6,144 token limit per the route record, Not published). It is recorded as failed (`artifacts/asks.jsonl`, failed true), not scored and not retried, and it is the one call not model-proven (251 of 252). The first pass stopped on it (batch log line `STOP` at 2026-12-20T09:39:42Z); the arm was resumed after the harness was changed to count such a failure and continue (operator's account; the next ask line in the log is at 09:49:18Z). The other three arms had 0 such failures. The change was made between asks of one arm, so asks before and after it ran under different harness code.
- **Arms ran one after another, at different times**, from 06:10Z to 15:51Z, not interleaved. Server load, clocks and anything else that changed in between is unknown; differences in seconds per ask between arms include any such drift.
- **The low effort arm has many unreadable answers: 37 of 252** (16 old wording, 21 new), against 16, 21 and 9 for the other arms, and 13 of its 54 asks under the new wording on planted items. They count as neither a catch nor a miss, so the low effort quality counts rest on fewer lines (251 scored lines against 270 to 277).
- **Three repeats**, so counts and not rates; repeat to repeat ranges in Results are as large as most differences between arms.
- **Client side model proof only**: the model name and the engine fingerprint in each response are the server's own statements.
- **Planted items are crude and written by other models** (the base text by one model family, the extra lines and author reasons by another, per 0026), so agreement on them says only that a checker can see a plain case.
- **Suspect key entries**: the key is one builder's judgement and was not changed after any run; the reopen lines the checkers jointly miss (old wording) and the N24 NEW line are the entries 0026 marked as in doubt.
- **The hardware is inferred, not captured**, and the soft close plug-in is experimental, so its behaviour on another build is not implied.

## How we know
- Counts are the report's per-cell counts (`artifacts/matrix-report.json`, the four arms of the report with `spec` and `set` removed and the three hosted arms left out; the removed arms equal the copy in 0026 except for two zero-count `length_failures` fields per hosted arm, one at arm level and one inside `model_proof`, that the later report adds), checked against the per-ask files: the asks, unreadable answers, failed ask and seconds in each `artifacts/asks.jsonl` equal the report's asks done, unreadable list, length failures and seconds total for the arm. The per-repeat table and the thinking figures were computed by this entry's author from the per-ask result files with the same scoring code as the report, one repeat at a time; the per-repeat sums equal the report's cells (for example hard4096 old: 130 scored lines, 116 agreeing).
- Hosted figures are not re-derived here; see 0026.
- Causes are not established. Observed with the soft close and effort settings, no mechanism claimed: forced closes fell from 148 to 2 (soft close 4,096) and to 59 (low effort); the unreadable answers rose to 37 of 252 under low effort.
- Verdict words and counts, not answer or thinking text, are published; the text quotes the prompts.

## Sources
- Per run, in [runs/2026-12-20-hard4096](runs/2026-12-20-hard4096/), [runs/2026-12-20-soft4096](runs/2026-12-20-soft4096/), [runs/2026-12-20-soft8192](runs/2026-12-20-soft8192/) and [runs/2026-12-20-hard4096-low](runs/2026-12-20-hard4096-low/): `run.md`, `environment.md`, `results.jsonl` (one line per wording and item class, including the `all` cells) and `artifacts/` (`asks.jsonl`: item id, item class, wording, repeat, seconds, thinking token count, forced close flag, soft header matched yes, no or not applicable, finish reason, readable, failed, unreadable code, no text; `per-repeat.jsonl`; `batch.log` unchanged). Folder dates are the UTC date of each arm's first ask.
- Entry level, in `artifacts/`: [matrix-report.json](artifacts/matrix-report.json), the report restricted to the four arms of this entry with `spec` (the name of the private specification) and `set` (a local path) removed.
- Not published, cannot be scrubbed (private project text): the frozen prompts, the answer key and the two phrasings of the rule; the answer and thinking text of each ask; the per-ask request and response records (they carry the server address). No procedure.md: the commands name the frozen prompts.
- Precedent and the hosted arms on the same prompts: [0026](../0026-checker-models-rule-following-review-frozen-prompts/). Same engine build and model family on benchmark tasks: [0023](../0023-vllm-qwen4-hi2-v6-and-v5-aider-thinking-on-off/).
