# Procedure

Two configurations, one launch each. Everything here describes what the operator's harness did on 2026-12-11; the harness scripts, the benchmark client (`bench_conc.py`) and the aider capture wrapper are not in this repository, so this is a description, not a runnable script. `$MODEL_DIR` is the checkpoint directory, `$STATE` a directory for caches, `$OUT` the run's output directory, `$PORT` 8401.

## Preconditions
- The production Flash-Next service was stopped by the harness before the first arm and restored afterwards (outside this entry). One container named `vllm-v031`, removed and confirmed gone between the arms. VRAM was 16 MiB per card before each launch (`artifacts/sampler.log`).
- GPU performance level left as found (`auto`). ECC off, kernel and image as in each run's `environment.md`.

## Server launch
The line of each run is its `artifacts/docker_cmd.txt`; it is the shape of [0021](../0021-qwen4-35b-a3b-vllm-hi2-4bpw-tp2-mtp/procedure.md) with the image `ghcr.io/.../vllm-rdna@sha256:71fbd0e0...c14c88` (engine `0.34.0.post2.dev114+gc534871d9`) and `$MODEL_DIR` the HI2 v6 checkpoint (run `2026-12-11-hi2v6-tp2`) or the HI2 v5 checkpoint (run `2026-12-11-hi2v5-tp2-aider`), alias `qwen4-35b-hi2`. Compared token by token with 0021's line, the only differences are the image digest, the cache-folder mounts and, for v6, the model mount. No reasoning parser and no `--quantization` flag; MTP 2.

## Stages
Run in order against the one running server; a stage ran only if the server was healthy and the stage's cap fitted before the deadline.
- Speed (v6 `s1_speed`: warm-up, `single12k_cold`, `single12k_warm`, `x4_cold`, `x4_warm`; v5 `s1_speed12k`: `single12k_cold` and `single12k_warm` only): one `bench_conc.py` call per seed with `--url http://localhost:$PORT --vllm --model qwen4-35b-hi2 --tokens-per-char 0.27 --prompt-tokens 12000 --no-think`; cold and warm single-stream `--conc 1 --max-tokens 600`, four-stream `--conc 4 --max-tokens 400`; seeds 0 to 2 cold and 0 to 3 warm (seed 0 primes). Commands: `artifacts/cells/*.cmds.txt`.
- Aider stages: `docker run` of the `aider-benchmark` image with the 60-exercise subset mounted read-only and a settings file written per stage, started through the harness's capture wrapper (`aider_capture.py`), which records the parameters of every HTTP request and response (not the messages):

```
python3 /cfg/aider_capture.py ./benchmark/benchmark.py /results/run --model openai/qwen4-35b-hi2 \
  --edit-format whole --tries 2 --threads 4 --exercises-dir polyglot-subset60 \
  --read-model-settings /cfg/model-settings.yml --new
./benchmark/benchmark.py --stats /results/run | tee /results/stats.txt
```

The exact command is `artifacts/stages/<stage>/command.txt` and the settings are `model-settings.yml` (also in `expect.json`) of each stage: whole-file format, no repository map, no streaming, `use_temperature` 0, 1.0 or 0.7, `extra_params.timeout` 600 or 1800, and under `extra_body` the `chat_template_kwargs` (`enable_thinking` false, or true with `reasoning_effort` high), `skip_special_tokens: false` and, where sent, `top_p`, `top_k`, `min_p`, `presence_penalty`. The thinking-on settings set `reasoning_tag: think` so that aider cuts the reasoning off the reply. After the first response of a stage, a check compared the wire parameters with the expected ones (`PARAMS_VERIFIED`, or a mismatch marker; none was written) and looked for a closing think tag in the reply.

## Derived figures
- `python3 -I columns.py <run dir>` (the harness's six-column script) prints `artifacts/columns-output.txt` for the v6 run. It cannot run on the v5 run (no `x4_warm` rows); that file holds the two available figures recomputed with the same definitions: decode and first token over all cold rows, warm first token over seeds 1 to 3 rows whose `cached_tokens` is above 0.
- Each `stage_report.txt` is the harness's summary of aider's `stats.txt` and of the capture (wire attempts, status codes, slowest request, reasoning evidence). `exercise-results.tsv` is built from aider's per-exercise result files (`pass_try1` is the first test outcome, `pass_within_2` any); its pass counts equal the stage reports.
- Per-call means, pooled medians and the MTP sums in `results.jsonl` were computed from `artifacts/cells/*.jsonl` and `artifacts/server-excerpts.txt` for this entry.
