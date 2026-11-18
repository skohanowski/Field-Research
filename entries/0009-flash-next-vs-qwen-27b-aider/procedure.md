# Procedure

This entry has no runs of its own; it compares five runs held in other entries. The commands below are the ones those runs used, with paths replaced by variables. `LLAMA_HIP_SRC` is a llama.cpp checkout at commit `6ef57cca0890d25e883a918bfc047ce42743434f` with the HIP build in `build/bin`; `MODEL_DIR` holds the GGUF files; `AIDER_BENCH_DIR` holds the 60-exercise subset and the aider model-settings file; `RESULTS_DIR` receives the aider output. The settings file pins whole-file format, no repository map, temperature 0 and no streaming for the served alias. Measurement cells are described in [method/README.md](../../method/README.md).

## flash-sdma-on

Source: [run 2026-11-09-second-attempt](../0007-flash-next-hip-sdma/runs/2026-11-09-second-attempt/artifacts/cmdline.txt). `HSA_ENABLE_SDMA` is left unset.

```
HIP_VISIBLE_DEVICES=0,1 $LLAMA_HIP_SRC/build/bin/llama-server \
  -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf --alias local-flash-next-iq3 \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja \
  --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

## flash-sdma-off

Same command with `HSA_ENABLE_SDMA=0` added to the environment (earlier run: [cmdline.txt](../0007-flash-next-hip-sdma/runs/2026-11-09-earlier-reference/artifacts/cmdline.txt); rerun: [cmdline.txt](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/artifacts/cmdline.txt), where the recorded line omits the prefix and the rerun's [invariants.txt](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/artifacts/invariants.txt) records `HSA_ENABLE_SDMA=0`).

## qwen-27b

Source: [run 2026-11-09-arm-a27](../0004-qwen-27b-llama-cpp-hip/runs/2026-11-09-arm-a27/artifacts/cmdline.txt). One GPU, MTP drafting, `HSA_ENABLE_SDMA` unset.

```
HIP_VISIBLE_DEVICES=1 $LLAMA_HIP_SRC/build/bin/llama-server \
  -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf --alias local-qwen-27b \
  -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max 3 \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja \
  --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

## Aider run (all configurations)

Replace `ALIAS` with `local-flash-next-iq3` or `local-qwen-27b`.

```
docker run --rm --network host --memory=12g --memory-swap=12g -e AIDER_DOCKER=1 \
  -e AIDER_BENCHMARK_DIR=/benchmarks -e OPENAI_API_BASE=http://localhost:8400/v1 -e OPENAI_API_KEY=local \
  -v $AIDER_BENCH_DIR/polyglot-subset60:/benchmarks/polyglot-subset60:ro \
  -v $AIDER_BENCH_DIR/model-settings.yml:/cfg/model-settings.yml:ro \
  -v $RESULTS_DIR:/results aider-benchmark bash -c \
  'cd /aider && ./benchmark/benchmark.py /results/run --model openai/ALIAS --edit-format whole --tries 2 \
   --threads 4 --exercises-dir polyglot-subset60 --read-model-settings /cfg/model-settings.yml --new'
```

## Four-stream cells

Four simultaneous requests of about 12000 tokens, 400 output tokens, reasoning off, three seeds; the warm cell excludes a primer seed 0. Command shape recorded in each run's `x4_cold` and `x4_warm` cells: `bench_conc.py --prompt-tokens 12000 --conc 4 --runs 1 --max-tokens 400 --no-think --cold|--warm --seed N`. The client `bench_conc.py` is not published.

## Comparison

```
python3 -I artifacts/compare_aider.py SDMA_ON.tsv SDMA_OFF_EARLIER.tsv QWEN27B.tsv SDMA_OFF_RERUN.tsv
```

The four arguments are the `artifacts/aider-per-exercise.tsv` files of the second attempt, the earlier run, qwen-27b and the rerun, in that order.
