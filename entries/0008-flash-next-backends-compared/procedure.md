# Procedure

One section per configuration, in the order they ran. Common to all four: Qwen3.8-Flash-Next UD-IQ3_XXS, four GGUF shards (10946618, 49946027488, 4869325888 and 28800138432 bytes), 4 slots of 49152 tokens (`-np 4 -c 196608`), two V620 cards with the layers split 1:1. The cells and the thermal guard are described in [method/README.md](../../method/README.md). Paths below are variables: set `LLAMA_HIP_SRC`, `LLAMA_VK_SRC`, `MODEL_DIR`, `STRATA_PYTHON`, `STRATA_SRC`, `RUN_DIR` and `EXPERT_PROFILE` for your machine. The benchmark client, the thermal publisher and the original guard script are not in this repository, so the cells cannot be repeated from here alone.

## hip-ram-table (formerly E0015 procedure.md)

- Model alias `local-flash-next-iq3`.
- Backend: llama.cpp HIP build, source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, clean working tree at launch, server version string `b12191-6ef57cca0`, binary sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`. The same binary served the hip-sdma-off configuration below.
- Hardware: two V620 (gfx1030); see [hardware/v620x2-vm.md](../../hardware/v620x2-vm.md). The environment was captured after the runs.

Launcher: `runs/2026-11-09-matrix-hip-ram-table/artifacts/start_server.sh` (parameterised copy; `--dry-run` prints the command). Recorded command line (`artifacts/cmdline.txt`, paths replaced by variables), shown with line breaks:

```
HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0 \
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --alias local-flash-next-iq3 -ngl 99 --split-mode layer --tensor-split 1,1 \
  --lazy-mode off --load-mode none --spec-type none -ot per_layer_token_embd=CPU \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

- `HSA_ENABLE_SDMA=0` disables the SDMA engine copy path of the ROCm runtime.
- `--lazy-mode off` with `-ot per_layer_token_embd=CPU` reads the per-layer token embedding table into host RAM instead of memory-mapping it. The original launcher's comment gives its size as 27465 MiB and notes that with `--lazy-mode on` the `-ot` override would have no effect; the loader source was not re-read.
- The core-file size limit was raised to unlimited before the launch (`ulimit -c unlimited`).
- The run bound the server to all interfaces (`0.0.0.0`); the launcher defaults to `localhost`.
- Aider: `runs/2026-11-09-matrix-hip-ram-table/artifacts/aider-model-settings.yml` and `aider-command.txt`; the runner is [method/run_aider.sh](../../method/run_aider.sh).

Deviations from the method:

- `single12k_warm` ran seeds 0 to 2 only: two measured runs instead of three.
- The OpenCode probe set was not run.
- First launch of the sequence, so no start-to-start gap applies; the guard margin at launch was 66.0 C.
- The guard thresholds in `method/thermal_guard.sh` match the original guard script called by this matrix's launcher (15 C margin, 6 GiB memory, the same kernel-log pattern); that script is not in this repository.

## vulkan (formerly E0016 procedure.md)

- Model alias `local-flash-next-iq3-vulkan`.
- Backend: llama.cpp Vulkan build, source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, clean working tree at launch, server version string `b12191-6ef57cca0`, binary sha256 `8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e`. Driver: Mesa RADV 25.2.8 (version as installed at the later environment capture).
- Hardware: two V620 (gfx1030, shown to Vulkan as `AMD Radeon Pro V620 (RADV NAVI21)`). A third Vulkan device (llvmpipe, a CPU renderer) exists and is never selected.

Launcher: `runs/2026-11-09-matrix-vulkan/artifacts/start_server.sh` (parameterised copy; `--dry-run` prints the command). Recorded command line (`artifacts/cmdline.txt`, paths replaced by variables), shown with line breaks:

```
GGML_VK_VISIBLE_DEVICES=0,1 \
$LLAMA_VK_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --alias local-flash-next-iq3-vulkan -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 \
  --lazy-mode on --load-mode none --spec-type none \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

- Before launching, the launcher lists the Vulkan devices and refuses to start unless exactly two V620 RADV devices are listed and no llvmpipe device is among them.
- The run bound the server to all interfaces (`0.0.0.0`); the launcher defaults to `localhost`.
- No `HSA_*` or `HIP_*` variable applies. The core-file size limit was not raised for this arm, and no core-file setting is recorded.
- Aider: `runs/2026-11-09-matrix-vulkan/artifacts/aider-model-settings.yml` and `aider-command.txt`; the runner is [method/run_aider.sh](../../method/run_aider.sh). This arm mounted its own copy of the settings file (a multi-entry file whose entry for this alias is the one kept here).

Deviations from the method:

- The OpenCode probe set was not run.
- The start-to-start gap before this launch was 2 h 18 min 52 s; the guard margin at launch was 58.0 C.
- The guard thresholds in `method/thermal_guard.sh` match the original guard script called by this matrix's launcher; that script is not in this repository.

## strata (formerly E0017 procedure.md)

- Model: the same four GGUF shards, read in place (`--native`), plus a converted weight pack. Served under the model name `strata-ud-iq3_xxs-smoke`.
- Engine: Strata HIP engine, version 0.1.59.1 (`runs/2026-11-10-matrix-strata/artifacts/engine-log-head.txt`, line 54); source commit and binary hash not recorded.
- Hardware: two V620 (gfx1030); layer split chosen automatically across GPUs 0 and 1.
- Slots: 4 (`parallel: 4`, `--batch 4` in two batch groups of two slots), with a maximum context of 49152 tokens.

Launcher: `runs/2026-11-10-matrix-strata/artifacts/start_strata.sh` with `strata-config.template.json` (parameterised copy; `--dry-run` prints the resolved absolute paths and the launch command). Configuration as run: `artifacts/config-as-run.json` (paths replaced by variables). Recorded command line (`artifacts/cmdline.txt`):

```
$STRATA_PYTHON $STRATA_SRC/strata.py serve --profile $RUN_DIR/config.json --host localhost --port 8500
```

Engine arguments in the profile: `--mmap-experts --ple-io ram --kv int8 --max-context 49152 --expert-profile $EXPERT_PROFILE --expert-cache auto --prefill 512 --spec 4`, with `mtp` false and environment `STRATA_HIP_ADAPT_KERNEL_COPY=1`. The engine command in the log carries `--layer-split auto --batch 4` after the profile arguments (engine log line 1).

- `--mmap-experts` maps the experts from the model files instead of loading them; the OS page cache supplies them as the GPU's expert cache fills.
- `--ple-io ram` loads the per-layer embedding table into RAM; the engine log states it was not locked (memory-lock limit 5.8 GiB).
- `--kv int8` stores the KV cache as 8-bit integers (the llama.cpp configurations use q8_0). `--spec 4` enables speculative drafting.
- Prompts for the timed cells were sized with `--tokens-per-char 0.2565` instead of the server tokenizer, giving 12001 to 12012 prompt tokens.
- The timed cells were driven with the client flag `--no-think`. The aider run was served with reasoning enabled (thinking budget about 35000 tokens in the server's progress lines). The aider settings file pins whole-file format, no repository map, temperature 0 and no streaming for the model name.
- The expert-profile file is a binary built in an earlier smoke stage; it is not included and how it was built is not recorded.

Deviations from the method (see [method/README.md](../../method/README.md), "Comparing configurations"):

- The reasoning setting differs for the aider cell: reasoning was on. The cell was aborted and reports no score.
- Neither warm cell is warm: `cache_n` was 0 on every measured row.
- Prompts were sized by a characters-per-token ratio, not the server tokenizer.
- The as-run launcher did not run the thermal guard before the server launch (the guard ran before every benchmark seed). The parameterised launcher in `artifacts/` does run it.
- The OpenCode probe set was not run (documented).
- The start-to-start gap before this launch was 1 h 59 min 4 s.

## hip-sdma-off (formerly E0014 procedure.md, matrix rerun)

The launch of this configuration is the `sdma-off` section of [entry 0007's procedure.md](../0007-flash-next-hip-sdma/procedure.md). The command line of this run is `runs/2026-11-10-matrix-hip-sdma-off/artifacts/cmdline.txt`, and the launcher is `runs/2026-11-10-matrix-hip-sdma-off/artifacts/start_server.sh`. It is the hip-ram-table command with `--lazy-mode on` and without `-ot per_layer_token_embd=CPU`:

```
HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0 \
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --alias local-flash-next-iq3 -ngl 99 --split-mode layer --tensor-split 1,1 \
  --lazy-mode on --load-mode none --spec-type none \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

- Same binary as hip-ram-table (sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`, commit `6ef57cca0890d25e883a918bfc047ce42743434f`).
- `--lazy-mode on` memory-maps the per-layer token embedding table and reads it on demand. The resident set at the last sampler reading was 8.90 GiB (9336720 kB).
- The core-file size limit was raised to unlimited before the launch.
- The run bound the server to all interfaces (`0.0.0.0`); the launcher defaults to `localhost`.
- Aider: `runs/2026-11-10-matrix-hip-sdma-off/artifacts/aider-model-settings.yml` and `aider-command.txt`.
- The start-to-start gap before this launch was 3 h 42 min 45 s; the guard margin at launch was 60.0 C. The OpenCode probe set was not run.
