# Procedure

Nine arms in two harness runs, one launch each, one aider stage each. Everything here describes what the operator's harness did on 2026-12-11 to 2026-12-13; the harness scripts and the aider capture wrapper (`aider_capture.py`) are not in this repository, so this is a description, not a runnable script. `$MODEL_DIR` is the checkpoint or GGUF directory, `$OUT` the arm's output directory, `$PORT` 8401.

## Preconditions
- The production Flash-Next service was stopped by the harness before the first arm of each attempt and restored after the last (outside this entry). One server at a time on port 8401; each arm's server was stopped and confirmed gone before the next launch (a recorded pid and start time for llama.cpp, a named container for vLLM). VRAM was 16 MiB per card before each launch (`artifacts/sampler.log`).
- Guard before each arm and every few minutes during it: thermal margin of at least 15 C, host MemAvailable of at least 6 GiB (integer GiB, `guard_on.sh`), no new amdgpu kernel event. A trip stops the arm, skips the rest of the sequence and restores the service. The rerun added a 5 s per-process and per-container memory log (`memwatch.log`; the lowest HOST lines are in `memory-lines.txt`, and the file is not copied whole because its PROC lines carry process command lines).
- GPU performance level left as found (`auto`); ECC off; kernel and images as in each run's `environment.md`.

## Server launch
- vLLM arms: `artifacts/docker_cmd.txt` of each run (the 27B: tensor parallel 2, GPTQ, MTP 2, `--max-model-len 131072`, `--max-num-seqs 4`, image dev112; Qwen4 HI2: tensor parallel 2, expert parallel, MTP 2, `--max-model-len 65536`, image dev114, the line of [0023](../0023-vllm-qwen4-hi2-v6-and-v5-aider-thinking-on-off/procedure.md)). No reasoning parser.
- Flash-Next arms: `artifacts/cmdline.txt` of each run (llama.cpp Vulkan `llama-server`, both devices, layer split, 4 slots of 49,152 tokens, `-b 4096 -ub 1024`, q8_0 KV cache, `--reasoning on --reasoning-budget -1 --reasoning-format deepseek`, `--chat-template-kwargs {"reasoning_effort":"medium"}` and the sampler flags). After the load, the harness read the launch line from `/proc` and `/props` and required both to carry the stage's sampler and reasoning flags (`server_sampler_proof.txt`); a mismatch fails the arm before aider starts.

## Aider stage
`docker run` of the `aider-benchmark` image with the 60-exercise subset mounted read-only and a per-stage settings file, started through the harness's capture wrapper, which records the parameters of every HTTP request and response (not the messages) in `wire_requests.jsonl` by wrapping `httpx.Client.send`, so each client retry is a row:

```
python3 /cfg/aider_capture.py ./benchmark/benchmark.py /results/run --model openai/$ALIAS \
  --edit-format whole --tries 2 --threads 4 --exercises-dir polyglot-subset60 \
  --read-model-settings /cfg/model-settings.yml --new
./benchmark/benchmark.py --stats /results/run | tee /results/stats.txt
```

The exact command is `artifacts/stage/command.txt`, the settings `model-settings.yml`: whole-file format, no repository map, no streaming; vLLM arms `use_temperature` 0.7, `extra_params.timeout` 1800 or 3600 and under `extra_body` the `chat_template_kwargs` (`enable_thinking` true, `reasoning_effort`), `skip_special_tokens` false, `top_p`, `top_k`, `min_p`, `presence_penalty`, with `reasoning_tag: think`; Flash-Next arms `use_temperature` false and no `extra_params`, so aider sends neither a sampler nor a timeout (its default is 600 s). After the first response, a check compared the wire parameters with the expected ones (`PARAMS_VERIFIED`; none of the mismatch markers was written) and checked that the first reply contained reasoning (thinking on). The stage ends when aider exits or at the stage cap, when the harness kills the aider container (rc 137) and keeps the partial results.

## Derived figures
Run against the operator's copy of each stage's `run/<language>/exercises/practice/<exercise>/` folders; the folders of the exercises with an error output, an API timeout or left unfinished are published as `aider-files/` of each arm, every exercise's results as `aider-results.jsonl` and every `> litellm` line as `litellm-lines.txt`:
- `exercise-results.tsv`: one row per exercise from `.aider.results.json` (`tests_outcomes`, `num_error_outputs`, `num_malformed_responses`, `num_exhausted_context_windows`, `test_timeouts`, `duration`); `api_timeouts` and `bad_requests` are `grep -c '^> litellm.Timeout'` and `grep -c '^> litellm.BadRequestError'` of `.aider.chat.history.md`. An exercise without a result file has `finished` 0 and `na` cells. Every arm's pass counts (within 2 tries, first try) and error-output count equal the stage report, and the error-output count equals malformed plus context window plus API timeouts plus HTTP 400 in every arm.
- Wire counts: attempts, status codes, `ReadTimeout` exceptions, `finish_reason` length, slowest `elapsed_s` and largest `completion_tokens` from `wire_requests.jsonl`.
- `server-cancelled-requests.txt`: every `stop: cancel task, id_task = N` line of `server.log` with its line number, and the last `print_timing ... n_gen = X, tg = Y t/s` line of the same task before it; `server-excerpts.txt` holds the same lines exactly as in the log, with their line numbers (the first dot of a time stamp shown as a colon).
- `memory-minimum.txt`: the lowest `memavail_kb` of `sampler.log` (30 s) and of the HOST lines of `memwatch.log` (5 s); GiB = kB / 1048576.
- Malformed shape: for each of the 10 rerun outputs with the `No filename provided before ``` in file listing` notice, the first opening code fence of the reply after the first closing think tag in the notice's reply (the whole reply where the history has none) and the three lines before it (`artifacts/malformed-excerpts.txt`).
- `context-window-mapping.txt`: the wire rows with status 400 or `finish_reason` length matched to the exercises with `num_exhausted_context_windows` above 0 by the time the exercise's results file was written (0 to 5 s after the event's end).
- Overlap of malformed exercises with 0023: the exercises with `malformed_responses` above 0 in this entry's and 0023's `exercise-results.tsv` files.
