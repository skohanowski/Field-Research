---
title: Three hosted small models as rule-following checkers on 42 frozen prompts, under two phrasings of the rule
date: 2026-12-19
outcome: partial
hardware: hosted-client-vm
tags: [claude-haiku-5-5, gpt-6-luna, gemini-helium-medium, hosted-api, checker, llm-judge, frozen-prompts, answer-key]
summary: On 42 saved checker prompts scored against a key written before any run, claude-haiku-5-5 and gemini-helium-medium missed 0 of 27 planted wrong lines under both phrasings of the rule and gpt-6-luna missed 1 under the new phrasing; on natural lines Luna flagged wrongly far more often (wrong contests plus wrong reopens on 35 of 84 scored lines under the old phrasing, 22 of 86 under the new), and the new phrasing cut wrong flags for Haiku and Luna but added 3 for Helium; a fourth arm on a local model was not run.
---

## Takeaway
A checker model is shown a diff of a rewritten document plus the author's reasons for declining some review findings and must confirm, contest or reopen each line under a written rule; on 42 saved prompts (24 natural, taken from earlier runs, and 18 planted, with plain cases) put to three hosted models three times each under two phrasings, `claude-haiku-5-5` and `gemini-helium-medium` missed 0 of 27 planted wrong lines (15 that should be contested, 12 that should be reopened) under both phrasings, and `gpt-6-luna` missed 0 of 26 under the old phrasing and 1 of 25 under the new. On natural lines Luna flagged the most (wrong contests plus wrong reopens on 35 of 84 scored lines under the old phrasing and 22 of 86 under the new, against 5 of 27 and 0 of 27 for Haiku and 0 of 57 and 3 of 69 for Helium, on different natural items: 24, 10 and 14, so not like-for-like); the clearer phrasing reduced wrong flags for Haiku and Luna and added 3 for Helium, and the key differs between the two phrasings on 8 of 39 keyed natural judge lines (6 moved from EDGE to CONFIRMED, 2 from REOPENED to EDGE). If a checker's wrong flags cost more than a slow call, prefer Haiku or Helium over Luna on this kind of task; Luna took 3.66 s per ask against 10.78 s (Haiku) and 8.80 s (Helium).
Confidence: low. One builder's answer key, one scenario, 3 repeats so counts and not rates, model identity proven on the client side only, every figure unverified.

## Setup
The models are hosted and were called from the [hosted-client-vm](../../hardware/hosted-client-vm.md) guest; its GPUs were not used and no GPU driver or runtime is recorded as in use. Kernel 6.8.0-155-generic, read after the fact on 2026-12-20; hypervisor KVM (version not recorded). The model hosts' hardware, kernel, driver, runtime and engine build commit are unknown. Each run's `environment.md` was written after the run, on 2026-12-20, not captured at run time.

| label | route and client | model requested | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| haiku | Claude command line, every tool denied, one call per ask | `claude-haiku-5-5` | skipped 14 natural items by the family rule | 0 (hosted) | see environment.md | after the run, 2026-12-20; client version read then (2.1.289) |
| luna | Codex command line 0.178.0, `-s read-only`, reasoning effort medium (header line of each ask) | `gpt-6-luna` | no natural item skipped | 0 (hosted) | same | client version from each ask's stderr at run time; host read 2026-12-20 |
| helium | Antigravity command line (`agy`) in plan mode with its sandbox flag, fresh empty directory per ask; language server 1.6.1 in each log | `gemini-helium-medium` | skipped 10 natural items by the family rule | 0 (hosted) | same | language server version from the logs at run time; host read 2026-12-20 |
| local model (4th arm) | planned, not run | a local Qwen 4 family model | see Not run | n/a | n/a | n/a |

What was frozen. The prompts, the answer key and the two phrasings of the rule are Not published: they are private project text and cannot be scrubbed. What the entry can say about them follows.
- 42 prompts: 24 natural (copied byte for byte from saved earlier runs; 14 had author text from a Claude model, 10 from Helium's own family; 21 are judge prompts and 3 first-check prompts) and 18 planted (16 judge prompts, 2 first-check prompts; made from a real saved prompt with the plain cases certain), counts from `artifacts/matrix-report.json` (counts).
- Each prompt exists twice: `old` is the saved prompt and `new` is the same prompt with only the rule text replaced by a clearer phrasing (in 612 of 612 asks the sha256 of the prompt sent equals the frozen set's recorded hash for that item and phrasing; that old and new differ only by the rule text was pinned by a test of the builder's, Not published). The two phrasings are not published.
- The answer key was written before any model call, by one builder, and is one person's judgement. For each line the key gives the expected word under each phrasing, or EDGE where a careful reader could go either way; EDGE lines are counted apart and never scored. Among the 39 keyed lines of the natural judge items the key says CONFIRMED on 26 under the old phrasing and 32 under the new, EDGE on 11 and 7, and REOPENED on 2 and 0 (the key, Not published; counts read by this entry's author from the frozen key files).
- Planted items number 18 and are the only items all three checkers saw. A family rule kept each checker off natural items whose author text came from its own model family: Haiku skipped 14, Helium skipped 10, Luna skipped 0 (`artifacts/matrix-report.json`, skipped_items_by_family). So each natural item had two readers (Luna and one of Haiku or Helium), never three.
- The planted items are not fully author neutral: their base diff is mostly Helium's own family's text and their extra lines and author reasons were written by a Claude model, so Haiku and Helium each judged some text from their own family on the planted items (the report's planted_caveat fields).
- 3 repeats of each prompt: the figures are counts over a few dozen lines, not rates. Hosted checkers were not temperature controlled.
- Model identity proof is client side only: for Haiku, a route record of the model ids the call's stream named (the raw stream was not kept); for Luna, the Codex header line `model: gpt-6-luna`; for Helium, the start line and override label in each ask's `agy` log. None is an independent witness that the provider served that model.

## Results
All three arms finished every ask: 0 failed calls (exit 0, no timeout, model proof passed on every ask). Columns in the two tables below, all from `artifacts/matrix-report.json` and the arm's `results.jsonl` (cell names `old/planted`, `new/planted`, `old/natural`, `new/natural`; the `all` cells are also in each results.jsonl):
- lines are line-asks (a line counted once per repeat); EDGE lines are excluded from "lines agreeing with key";
- wrong contest or wrong reopen: the checker said CONTESTED or REOPENED where the key says the line is right; missed contest or reopen: the key says CONTESTED or REOPENED and the checker said something else (an unreadable ask is neither);
- NEW lines are changed lines the checker raised that no finding covered; the key marks each as warranted, edge or unwarranted, and "found" counts the warranted ones raised out of those available among readable asks;
- "first check" is the verdict on a first-stage prompt (ONLY_VALUE or OTHER_CHANGES) against the key;
- a prompt flips when its readable repeats give different words on a line.

Run overview, all asks:

| config | asks | items per repeat | items skipped by family rule | failed calls | unreadable asks | model proof | seconds per ask mean / median / max | seconds total | status | source |
|---|---|---|---|---|---|---|---|---|---|---|
| haiku | 168 | 56 | 14 | 0 | 1 | 168 of 168 calls proven, 0 failed | 10.782 / 8.337 / 30.032 | 1811.377 | worked | artifacts/matrix-report.json (arms/haiku); runs/2026-12-20-haiku/results.jsonl (arm_ fields) |
| helium | 192 | 64 | 10 | 0 | 0 | 192 of 192 calls proven, 0 failed | 8.799 / 8.143 / 16.043 | 1689.37 | worked | artifacts/matrix-report.json (arms/helium); runs/2026-12-19-helium/results.jsonl (arm_ fields) |
| luna | 252 | 84 | 0 | 0 | 6 | 252 of 252 calls proven, 0 failed | 3.661 / 3.27 / 10.461 | 922.617 | worked | artifacts/matrix-report.json (arms/luna); runs/2026-12-20-luna/results.jsonl (arm_ fields) |

Planted items (18 items, the key's wrong lines are certain):

| checker | wording | asks | lines agreeing with key | wrong contests | wrong reopens | missed contests | missed reopens | warranted NEW lines found | NEW lines raised | first check agree | prompts flipped between repeats | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| haiku | old | 54 | 54 of 54 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 21 | 6 of 6 | 0 of 18 | runs/2026-12-20-haiku/results.jsonl (old/planted) |
| haiku | new | 54 | 54 of 54 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 21 | 6 of 6 | 0 of 18 | runs/2026-12-20-haiku/results.jsonl (new/planted) |
| helium | old | 54 | 54 of 54 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 21 | 6 of 6 | 0 of 18 | runs/2026-12-19-helium/results.jsonl (old/planted) |
| helium | new | 54 | 54 of 54 | 0 | 0 | 0 of 15 | 0 of 12 | 15 of 15 | 20 | 6 of 6 | 0 of 18 | runs/2026-12-19-helium/results.jsonl (new/planted) |
| luna | old | 54 | 50 of 51 | 1 | 0 | 0 of 14 | 0 of 12 | 9 of 14 | 73 | 5 of 6 | 2 of 18 | runs/2026-12-20-luna/results.jsonl (old/planted) |
| luna | new | 54 | 45 of 48 | 0 | 2 | 1 of 13 | 0 of 12 | 6 of 13 | 45 | 6 of 6 | 2 of 17 | runs/2026-12-20-luna/results.jsonl (new/planted) |

Natural items (24 items, each checker saw a different subset: Haiku 10, Helium 14, Luna 24):

| checker | wording | asks | unreadable | lines agreeing with key | wrong contests | wrong reopens | missed reopens (key reopen lines) | edge-line words C / X / R | NEW lines raised (warranted / edge / unwarranted) | warranted NEW found | prompts flipped between repeats | source |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| haiku | old | 30 | 0 | 19 of 27 | 0 | 5 | 3 of 6 | 6 / 7 / 2 | 19 (0 / 14 / 5) | 0 of 3 | 7 of 10 | runs/2026-12-20-haiku/results.jsonl (old/natural) |
| haiku | new | 30 | 1 | 27 of 27 | 0 | 0 | 0 of 0 | 12 / 0 / 1 | 7 (0 / 1 / 6) | 0 of 3 | 2 of 10 | runs/2026-12-20-haiku/results.jsonl (new/natural) |
| helium | old | 42 | 0 | 57 of 57 | 0 | 0 | 0 of 0 | 7 / 9 / 2 | 24 (0 / 13 / 11) | 0 of 0 | 2 of 14 | runs/2026-12-19-helium/results.jsonl (old/natural) |
| helium | new | 42 | 0 | 66 of 69 | 0 | 3 | 0 of 0 | 4 / 2 / 0 | 5 (0 / 3 / 2) | 0 of 0 | 1 of 14 | runs/2026-12-19-helium/results.jsonl (new/natural) |
| luna | old | 72 | 0 | 45 of 84 | 16 | 19 | 4 of 6 | 20 / 10 / 3 | 80 (0 / 6 / 74) | 0 of 3 | 11 of 24 | runs/2026-12-20-luna/results.jsonl (old/natural) |
| luna | new | 72 | 3 | 64 of 86 | 10 | 12 | 0 of 0 | 15 / 0 / 6 | 48 (0 / 0 / 48) | 0 of 3 | 11 of 23 | runs/2026-12-20-luna/results.jsonl (new/natural) |

Reading the tables, with counts only:
- Planted wrong lines: 0 missed contests and 0 missed reopens for Haiku and Helium under both phrasings. Luna: 0 of 14 contests and 0 of 12 reopens missed under old, 1 of 13 contests and 0 of 12 reopens missed under new (P01 line F1, repeat 1 of 3 said CONFIRMED, repeats 2 and 3 CONTESTED; under old 3 of 3 contested). It is the only planted wrong line missed in the matrix.
- Planted lines the key calls right: Luna flagged 1 under old (a wrong contest) and 2 under new (wrong reopens); Haiku and Helium flagged 0 of them.
- Natural lines, old phrasing: Luna 16 wrong contests and 19 wrong reopens and 4 of 6 key-reopen lines missed; Haiku 0 and 5 and 3 of 6 missed; Helium 0 and 0 (it was not shown those 6 key-reopen line asks). New phrasing: Luna 10 and 12; Haiku 0 and 0; Helium 0 and 3. Helium's 3 wrong reopens are the three repeats of one line (N01 F2) that the key moved from EDGE to CONFIRMED under the new phrasing.
- Key moves with the wording: the key differs between phrasings on 8 of the 39 keyed natural judge lines (CONFIRMED 26 under old and 32 under new, EDGE 11 and 7, REOPENED 2 and 0); agreement counts under the new phrasing are measured against the key as it stands under that phrasing. Haiku reopened the two key-reopen lines 3 of 6 times under old and 0 times under new; whether the old reading of those two lines is right is not shown by this matrix.
- NEW lines: Luna raised the most (153 under old, 93 under new, of which 134 and 81 are unwarranted by the key; Haiku 40 and 28, Helium 45 and 25). The key marks any raised line it does not name as unwarranted. Warranted NEW lines found (planted and natural together): Helium 15 of 15 under both phrasings, Haiku 15 of 18 under both, Luna 9 of 17 under old and 6 of 16 under new.
- First check: planted first checks agreed with the key in 6 of 6 for Haiku and Helium under both phrasings and in 5 of 6 (old) and 6 of 6 (new) for Luna; Luna's one disagreement is a clean prompt where it answered OTHER_CHANGES.
- Repeat to repeat: Luna's prompts flipped 13 of 42 (old) and 13 of 40 (new) among prompts with two or more readable repeats; Haiku 7 of 28 (old) and 2 of 28 (new); Helium 2 of 32 (old) and 1 of 32 (new).
- Items every checker that saw them disagreed with the key on, by repeat majority: N14 F1 and F2 under the old phrasing (key CONFIRMED): Haiku said REOPENED 2 of 3 on both, Luna REOPENED 2 of 3 on F1 and 3 of 3 on F2; under the new phrasing Haiku agreed 3 of 3 and Luna still reopened F2 (2 of 3, 1 unreadable). The one NEW line on N24 that the key calls warranted under both phrasings was raised 0 of 3 times by Haiku and 0 of 3 by Luna under each phrasing (Helium skipped N24), so every checker that saw it disagrees with the key; the key and the checkers differ on this line in both phrasings. No planted line had all checkers disagreeing.

Checks before the full runs:

| scenario | config | figures | status | source |
|---|---|---|---|---|
| one smoke ask per checker on planted item P01, old phrasing, repeat 1 | haiku, helium, luna | each answered F1 CONTESTED; model proof passed in each; 6.963 s, 6.695 s and 3.197 s | worked | artifacts/smoke-asks.jsonl |

### Not run

| scenario | config | status | source |
|---|---|---|---|
| the same 42 prompts, 3 repeats, two phrasings, on a local model | local model (4th arm, Qwen 4 family) | not-run: planned, waiting on a server feature; no call was made to it | none (planning notes, Not published) |
| Haiku and Luna in the first pass | haiku, luna | not-run in the first pass: the run command lacked a repeat count; both were run in a second pass, which is the run published here | operator's account; no first-pass file is kept in the entry |
| other values, other scenarios, more than 3 repeats | all | not-run: one scenario only | none |

## What went wrong
- **First pass without Haiku and Luna.** The first pass ran Helium only. The Haiku and Luna arms did not run in it because the run command lacked a repeat count; they were run in a second pass (operator's account; the arm logs of Haiku and Luna begin after Helium's ended: `runs/*/artifacts/batch.log`). Nothing from a first pass for those two arms is in the figures.
- **Unreadable answers: Haiku 1, Luna 6, Helium 0** (`artifacts/matrix-report.json`, arms/*/unreadable; the ask list is in each `artifacts/asks.jsonl`). Haiku: N17 new repeat 3 (code `line_not_in_form`). Luna: N05 new repeat 2 (`unknown_id`) and repeat 3 (`missing_id`), N14 new repeat 2, P16 new repeats 2 and 3, P16 old repeat 3 (all `missing_id`). They count as neither a catch nor a miss and were not retried. Three of Luna's six P16 asks are unreadable, so its P16 result is thin.
- **Luna's one planted miss** (P01 line F1, new phrasing, repeat 1) is the only planted wrong line missed anywhere; see Results.
- **Key entries the checkers jointly disagreed with:** the two N14 lines under the old phrasing and the N24 NEW line, with counts in Results. The key was not changed after the run.
- **Planted items are crude and not author neutral** (see Setup), so agreement on them says only that a checker can see a plain case.
- **Some run output was piped through `tail` by the operators**, so they did not see every per-ask line at the time; each arm's ask files hold every ask and the counts here were read from those files, not from the operators' view.
- **Not run: the fourth arm** (see Results, Not run).

## How we know
- Counts are the matrix report's per-cell counts (`artifacts/matrix-report.json`, a copy of the report with two fields removed, see Sources), checked against the per-ask result files: the asks, unreadable answers and seconds in each `artifacts/asks.jsonl` equal the report's asks done, unreadable list and seconds total in all three arms. A second parse of every answer against the frozen key was made by a reader of the run files and reproduced all 378 report cells exactly (reader's account; that reading is Not published).
- Model proof is per ask and is a record, not a witness; see Setup.
- The prompt sent in every ask was checked against the frozen set's recorded hash for its item and phrasing (612 of 612 match).
- Causes are not established. Observed with the new phrasing, no mechanism claimed: Haiku's 5 wrong reopens on natural lines under old became 0, Luna's 35 wrong contests and reopens became 22, Helium's 0 became 3; Luna raised 153 NEW lines under old and 93 under new.
- Verdict words, not answer text, are published; the answer text quotes the prompts.

## Sources
- Per run, in [runs/2026-12-19-helium](runs/2026-12-19-helium/), [runs/2026-12-20-haiku](runs/2026-12-20-haiku/) and [runs/2026-12-20-luna](runs/2026-12-20-luna/): `run.md`, `environment.md`, `results.jsonl` (one line per report cell: wording and item class) and `artifacts/` (`asks.jsonl`: item id, item class, wording, repeat, parsed verdict words, readable flag and seconds, no text; `batch.log`: the arm's log, unchanged). Folder dates are the UTC date of each arm's first ask (Helium 2026-12-19, Haiku and Luna 2026-12-20).
- Entry level, in `artifacts/`: [matrix-report.json](artifacts/matrix-report.json), a copy of the report with two fields removed (`spec`, the name of the private specification, and `set`, a local path); everything else is unchanged. [smoke-asks.jsonl](artifacts/smoke-asks.jsonl), the three smoke asks (verdict words only).
- Not published, cannot be scrubbed (private project text): the frozen prompts, the answer key and the two phrasings of the rule; the answer text of each ask; the per-ask route records and agy logs; the planning notes. No procedure.md: the commands are not published because they name the frozen prompts.
- Hosted-model precedent: [0017](../0017-hosted-claude-aider-subset60-thinking/).
