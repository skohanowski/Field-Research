---
title: Hosted Claude Haiku 5.5 and Sonnet 5.5 on the 60-exercise aider subset, thinking at the model default and off
date: 2026-11-30
outcome: worked
hardware: v620x2-vm
tags: [claude-haiku-5-5, claude-sonnet-5-5, hosted-api, thinking, litellm, aider]
summary: On entry 0016's 60-exercise aider subset and harness, hosted claude-sonnet-5-5 passed 58 of 60 with thinking left at the model default and 56 with thinking set to between_tools, and claude-haiku-5-5 passed 51 at the default and 39 with thinking disabled, one run each; these are hosted-API pass counts, not like-for-like with the local Flash-Next arms (46 to 37 of 60, reasoning off).
---

## Takeaway
On the 60-exercise aider subset, with the harness, image tag and flags of entry [0016](../0016-flash-next-long-context-quants-and-gpu-hangs/)'s local arms, hosted `claude-sonnet-5-5` passed 58 of 60 within two tries with thinking left at the model default and 56 with `thinking: {type: between_tools}`, and `claude-haiku-5-5` passed 51 at the default and 39 with `thinking: {type: disabled}`, one run each. With thinking off, Haiku passed 12 fewer and Sonnet 2 fewer; the Sonnet gap is smaller than the six-pass difference between two runs of one configuration in [0009](../0009-flash-next-vs-qwen-27b-aider/), so only the Haiku gap stands out. These are hosted-API pass counts under different sampling and request settings from 0016's local Flash-Next arms (46, 41, 38 and 37 of 60, all with reasoning off), so they serve as a reference score, not an engine or throughput comparison; the local arms were run only with reasoning off, and no Flash-Next run with reasoning on has been completed on this subset (one Strata attempt in [0008](../0008-flash-next-backends-compared/) was aborted at 7 of 60), so the effect of reasoning on its score here is unmeasured.
Confidence: low. One operator, one run per arm, every figure unverified; that thinking was off in the full runs is shown only indirectly, and whether the model default actually thought is not shown (see How we know).

## Setup
The models ran on the hosted Anthropic API. The client was the aider benchmark container on the [v620x2-vm](../../hardware/v620x2-vm.md) guest; its GPUs were not used, so no GPU driver or runtime is recorded as in use. Hypervisor: KVM per the profile's Hypervisor row (line 12; version not recorded). Environment read after the fact on the day of the run (each run's `environment.md`): kernel 6.8.0-151-generic on the client; the model host's hardware and build are unknown.

| label | model (litellm name) | thinking field in the request | settings file | GPUs used | env captured |
|---|---|---|---|---|---|
| haiku-thinking-default | `anthropic/claude-haiku-5-5` | not set (model default) | [model-settings-hosted.yml](artifacts/model-settings-hosted.yml) | 0 (hosted) | after the fact, 2026-11-30 |
| sonnet-thinking-default | `anthropic/claude-sonnet-5-5` | not set (model default) | same | 0 (hosted) | same |
| haiku-thinking-off | `anthropic/claude-haiku-5-5` | `{type: disabled}` | [model-settings-hosted-nothink.yml](artifacts/model-settings-hosted-nothink.yml) | 0 (hosted) | same |
| sonnet-thinking-off | `anthropic/claude-sonnet-5-5` | `{type: between_tools}` | same | 0 (hosted) | same |

Common to all four, and to 0016's local arms M1 to M4: the same 60 exercises (the subset of [method/README.md](../../method/README.md); every arm here finished all 60), `--edit-format whole --tries 2 --threads 4`, aider `0.86.3.dev`, harness commit `5dc9490` (each `stats.txt`), image tag `aider-benchmark`, 12 GiB container memory, whole-file format, no repository map, no streaming, system prompt on, reminder `user`. litellm 1.82.3 is the pin in the aider source tree at that commit; the version installed in the image was not captured ([artifacts/aider-source-excerpts.txt](artifacts/aider-source-excerpts.txt)). Each run was launched with [artifacts/run_aider_hosted.sh](artifacts/run_aider_hosted.sh), in the order of the Setup table.

Differences from 0016's local arms, so these runs are not like-for-like with them under [method/README.md](../../method/README.md) (same model files, reasoning setting and prompt sizing required):

| setting | hosted arms (this entry) | 0016 local arms M1 to M4 | source |
|---|---|---|---|
| endpoint | hosted Anthropic API, `anthropic/` model prefix | llama.cpp Vulkan on the two V620s, `openai/` alias | `runs/*/artifacts/command.txt`; [0016](../0016-flash-next-long-context-quants-and-gpu-hangs/) |
| temperature | `use_temperature: false`, so none is sent (the settings file's comment says these models reject a non-default temperature; not tested here) | `use_temperature: 0.0`, and the server launched with `--temp 0` | settings files; [artifacts/local-arms-reasoning-flags.txt](artifacts/local-arms-reasoning-flags.txt) |
| output limit | `extra_params.max_tokens: 16000` | none set | settings files |
| reasoning | as in the Setup table | server launched `--reasoning off --reasoning-budget 0 --reasoning-format none` in all four | [artifacts/local-arms-reasoning-flags.txt](artifacts/local-arms-reasoning-flags.txt) |
| aider chat history limit | 8192 tokens in 60 of 60 exercise starts per arm | 1024 tokens in every exercise start | [artifacts/hosted-run-log-counts.txt](artifacts/hosted-run-log-counts.txt), [artifacts/local-arms-reasoning-flags.txt](artifacts/local-arms-reasoning-flags.txt) |

Aider derives the history limit from the model's input context (one sixteenth, between 1024 and 8192 tokens; [artifacts/aider-source-excerpts.txt](artifacts/aider-source-excerpts.txt)); it was not set by hand in either case.

## Results
All four runs started on 2026-11-30 (UTC). Every arm finished 60 of 60 exercises and exited 0. Token counts and cost are aider's own accounting from `stats.txt`; cost is in US dollars and was not checked against billing. Wall time is from the wrapper's last log line and is not comparable with 0016's local wall times.

| config | passed within 2 tries, of 60 | first try | with malformed responses | error outputs | user asks | prompt / completion tokens | wall s (aider s per exercise) | aider cost, USD | status | source |
|---|---|---|---|---|---|---|---|---|---|---|
| sonnet-thinking-default (start 17:05:49Z) | 58 | 51 | 0 | 0 | 18 | 246,223 / 164,190 | 348 (18.3) | 2.1343 | worked | runs/2026-11-30-sonnet-thinking-default/artifacts/stats.txt, run-log-last-line.txt |
| sonnet-thinking-off (start 17:49:57Z) | 56 | 48 | 1 | 1 | 39 | 401,315 / 123,567 | 254 (12.5) | 2.0383 | worked | runs/2026-11-30-sonnet-thinking-off/artifacts/stats.txt, run-log-last-line.txt |
| haiku-thinking-default (start 16:59:52Z) | 51 | 25 | 1 | 1 | 24 | 808,849 / 253,685 | 353 (18.9) | 0.2077 | worked | runs/2026-11-30-haiku-thinking-default/artifacts/stats.txt, run-log-last-line.txt |
| haiku-thinking-off (start 17:41:26Z) | 39 | 20 | 1 | 1 | 56 | 974,067 / 126,418 | 233 (8.9) | 0.1606 | worked | runs/2026-11-30-haiku-thinking-off/artifacts/stats.txt, run-log-last-line.txt |

Reference rows from [0016](../0016-flash-next-long-context-quants-and-gpu-hangs/) (same 60 exercises, all finished; local llama.cpp Vulkan, reasoning off, temperature 0; not like-for-like with the rows above, see Setup): Flash-Next IQ3_XXS 46 (first try 23), Q2_K_XL 41 (12), IQ2_XS 38 (17), Q2_0 37 (19), each with 0 malformed responses.

Checks before the full runs:

| scenario | config | figures | status | source |
|---|---|---|---|---|
| one-exercise smoke (python/affine-cipher), thinking at default, `--threads 1` | haiku, sonnet | 1 of 1 passed on the first try in each, 0 malformed | worked | artifacts/smoke/smoke-haiku-stats.txt, smoke-sonnet-stats.txt |
| one-exercise smoke, thinking off, aider `--verbose`, litellm debug log | haiku, sonnet | aider's request arguments include `max_tokens: 16000` and `thinking: {type: disabled}` (haiku) or `{type: between_tools}` (sonnet); response usage shows `reasoning_tokens=0`; 1 of 1 passed on the first try in each | worked | artifacts/smoke/smoke-nothink-haiku.log, smoke-nothink-sonnet.log |
| wire check: one litellm call per model, outside aider, reading the no-thinking settings file | haiku, sonnet | the logged request body to the API carries `max_tokens: 16000` and the `thinking` field unchanged; raw response `stop_reason` `end_turn`, `thinking_tokens` 0 | worked | artifacts/wire/claude-haiku-5-5.log, claude-sonnet-5-5.log, wire.py |

### Not run

| scenario | config | status | source |
|---|---|---|---|
| repeats of any arm | all | not-run: one run per arm | none |
| Flash-Next on this subset with reasoning on | local arms | not-run: no completed run; one Strata attempt in 0008 was aborted at 7 of 60 | entries/0008-flash-next-backends-compared/runs/2026-11-10-matrix-strata/run.md:15 |
| OpenAI or other hosted models | any | not-run | none |
| a per-response check that no thinking content came back in the thinking-off full runs | haiku-thinking-off, sonnet-thinking-off | not-run: the full runs were not verbose and logged no request or response bodies | artifacts/hosted-run-log-counts.txt |

## What went wrong
- **One malformed response in three of four arms** (haiku at default, haiku off, sonnet off), each also counted as one error output; sonnet at default had none. Which exercise they hit was not extracted.
- **The end times in `end_utc.txt` are not the end of the runs.** They are the operator's records and lie 4 to 278 s after the start plus the wrapper's own wall time (for example haiku-thinking-off: start 17:41:26Z plus 233 s against a recorded end of 17:49:57Z). Wall times above use the wrapper's figure.

## How we know
- Pass counts, malformed responses, error outputs, user asks, tokens, seconds per exercise and cost are aider's `benchmark.py --stats` output, copied unchanged into each run's `artifacts/stats.txt`; the same 60 exercise folders were present in every hosted run and match the method's list.
- Thinking off, shown indirectly: in the one-exercise smokes aider passed the `thinking` field to litellm with the values in the settings file, and a separate litellm call reading the same settings file sent it unchanged to the API and got `thinking_tokens` 0 back. The full runs used that settings file (`command.txt`) but logged no request or response bodies, so per-response absence of thinking across the 60 exercises was not checked; aider recorded `thinking_tokens: null` for every exercise in all four arms, which carries no information either way. Completion tokens fell with thinking off (Haiku 253,685 to 126,418, Sonnet 164,190 to 123,567), consistent with less thinking output but not proof of it.
- Thinking at the default: no thinking field was sent, and the files do not show whether either model thought; the higher completion counts are the only hint.
- `max_tokens` 16000 is in both settings files and in the smoke request; whether it was sent in every request of the full runs, and whether any response stopped at it, is not shown (no finish reason was logged in the full runs, [artifacts/hosted-run-log-counts.txt](artifacts/hosted-run-log-counts.txt)).
- No rate-limit, overload or API error line appears in any full run log (same file).
- Observed with thinking off, no cause established: both models asked the user more often (Haiku 24 to 56, Sonnet 18 to 39) and used more prompt tokens (Haiku 808,849 to 974,067, Sonnet 246,223 to 401,315).

## Sources
- Per run: `run.md`, `environment.md`, `results.jsonl` and `artifacts/` (`stats.txt`, `command.txt`, `start_utc.txt`, `end_utc.txt`, `run-log-last-line.txt`, `run.log`) in [runs/2026-11-30-haiku-thinking-default](runs/2026-11-30-haiku-thinking-default/), [runs/2026-11-30-sonnet-thinking-default](runs/2026-11-30-sonnet-thinking-default/), [runs/2026-11-30-haiku-thinking-off](runs/2026-11-30-haiku-thinking-off/), [runs/2026-11-30-sonnet-thinking-off](runs/2026-11-30-sonnet-thinking-off/).
- Entry level, in `artifacts/`: the two settings files (unchanged), the wrapper `run_aider_hosted.sh` and the smoke launcher `smoke.sh` (local paths replaced by placeholders and the credential env-file path replaced by `<ENV_FILE>`), `wire/` (the wire script and its two logs), `smoke/` (smoke commands, stats and logs), `hosted-run-log-counts.txt` and `local-arms-reasoning-flags.txt` (counts read from the published run logs, and excerpts of 0016's server command records), `aider-source-excerpts.txt`.
- Copies were edited only to replace local paths with `<SUBSET_DIR>`, `<SMOKE_SUBSET_DIR>` and `<WORK_DIR>`, the env-file path with `<ENV_FILE>`, API message and completion ids with `msg_<id>` and `chatcmpl-<id>`, and to strip terminal colour codes from the wire logs.
- Also published: each run's 60 per-exercise `.aider.results.json` files, in `runs/<run>/artifacts/aider-results/<language>/<exercise>.aider.results.json`. Only the container path `/results` was replaced by `<WORK_DIR>/<operator run folder>`; no ids needed replacing and every score, token count, cost, duration, outcome and model field is unchanged from the source. Also published, in each run's `artifacts/run.log`: the four full run logs (33,832, 21,532, 57,280 and 27,509 lines for haiku-thinking-default, sonnet-thinking-default, haiku-thinking-off and sonnet-thinking-off; line counts equal the source). Two replacements only: the container path `/results` became `<WORK_DIR>/<operator run folder>` (264, 204, 286 and 213 lines), and on the lines that `tools/check.py` flags as credential-like (a `token` or `secret` variable assigned in model-written exercise code; none is a credential) the flagged run of eight or more characters after the `=` was replaced by `<mask>`, keeping the rest of the line (18, 7, 14 and 7 lines, 46 in all). The counts read from them are in [artifacts/hosted-run-log-counts.txt](artifacts/hosted-run-log-counts.txt), re-derived from the published copies. The per-exercise working trees (solution code) and chat histories are also not published, and no figure here is drawn from them. No credential was read or copied.
