# Procedure

How each configuration of this entry was launched and measured. Both use the harness described in [method/README.md](../../method/README.md). Times are UTC. Paths are variables: `LLAMA_HIP_SRC` is the llama.cpp checkout with the HIP build, `MODEL_DIR` holds the model shards.

## sdma-on (formerly E0010 procedure.md)

### Configuration

- Model: Qwen3.8-Flash-Next, quantisation UD-IQ3_XXS, four GGUF shards (10946618, 49946027488, 4869325888 and 28800138432 bytes; not hashed). The per-layer token-embedding table (27465 MiB) is in shard 4.
- Backend: llama.cpp HIP build, source commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191, clean working tree at launch, binary sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`) in both four-slot aider runs. The same binary served the sdma-off configuration below. The single-slot load-mode-none run of this configuration (build f7591a6a0, b12190) is in entry [0003](../0003-flash-next-mmap-load-stall/runs/2026-11-08-cold-12k-load-none/).
- Hardware: two AMD Radeon Pro V620 (30704 MiB each) with 16 hardware threads and 47593 MiB of host memory visible to the server. All 49 layers on the two GPUs (`--split-mode layer --tensor-split 1,1`); the embedding table is mapped on the host (`CPU_Mapped`, 27465.95 MiB) and read lazily.
- Load mode `none` (the log prints `load_mode = none`), `--lazy-mode on`, `--spec-type none`.
- SDMA: the HIP runtime default (on). `HSA_ENABLE_SDMA` is not set by any launcher of the runs of this configuration.
- KV cache q8_0 for keys and values, flash attention on, `-b 4096 -ub 1024 -t 8 -tb 8`, `--no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift`, reasoning off, temperature 0. Slots and context: 4 slots of 49152 tokens (`-np 4 -c 196608`, no `--kv-unified`).

### Launch

Parameterised launchers: [start_server.sh](runs/2026-11-09-first-attempt/artifacts/start_server.sh) (also used by the second attempt; takes `--dry-run`, which prints the command) and [launch.sh](runs/2026-11-09-stall-isolation-sdma-on/artifacts/launch.sh) for the stall-isolation servers. They are written from the launcher text and are not the as-run files. Recorded command line, shown with line breaks, paths replaced by variables ([cmdline.txt](runs/2026-11-09-first-attempt/artifacts/cmdline.txt); the second attempt's line is identical):

```
HIP_VISIBLE_DEVICES=0,1 \
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --alias local-flash-next-iq3 -ngl 99 --split-mode layer --tensor-split 1,1 \
  --lazy-mode on --load-mode none --spec-type none \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

- `--lazy-mode on` memory-maps the per-layer token-embedding table and reads it on demand; `--load-mode none` changes only how the GPU-resident tensors are read in.
- The stall-isolation servers E1 and E1b (nothing added to the environment) used the four-slot command line through `launch.sh`, with a load loop ([loadloop.sh](runs/2026-11-09-stall-isolation-sdma-on/artifacts/loadloop.sh)) of up to nine cold four-stream calls. The same launcher with `EXTRA_ENV=HSA_ENABLE_SDMA=0` gave the sdma-off servers E2 and E2b (next section).
- Aider: `aider-command.txt` of each aider run; the runner is the harness's `run_aider.sh`, aider commit `5dc9490`, `--edit-format whole --tries 2 --threads 4`.

### Deviations from the harness description

- The four-slot runs ran no single-stream cell; the second attempt ran no timed cell. The OpenCode probe set was not run.
- A monitoring loop (30 s: kernel-log read, GPU power and memory query, health request, memory counters) ran beside the server in the aider runs ([monitor_c3.sh](runs/2026-11-09-second-attempt/artifacts/analysis/monitor_c3.sh)). It did not run for E1 and E1b.
- The start-to-start gap was enforced from a marker file (900 s). The stall experiments' launcher wrote its own marker file and did not update the arm launcher's marker. A launch at 11:52:31 failed on an argument error before any server started ([E1-failed-attempt.txt](runs/2026-11-09-stall-isolation-sdma-on/artifacts/E1-failed-attempt.txt)). The launches of E1, E2, E1b and E2b followed one another at gaps of 15 min 5 s, 15 min 7 s and 15 min 6 s ([experiments-timeline.txt](runs/2026-11-09-stall-isolation-sdma-on/artifacts/experiments-timeline.txt) and the timeline in the sdma-off stall-isolation run).
- Guard thresholds and the original guard script are as in the harness description.

## sdma-off (formerly E0014 procedure.md)

### Configuration

- Model: Qwen3.8-Flash-Next, quantisation UD-IQ3_XXS, four GGUF shards (10946618, 49946027488, 4869325888 and 28800138432 bytes), served under the alias `local-flash-next-iq3`.
- Backend: llama.cpp HIP build, source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, clean working tree at launch, server version string `b12191-6ef57cca0`, binary sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`. The earlier run used binary sha256 prefix `9f0a8c1d` and commit prefix `6ef57cca0` (quality report excerpt in [report-excerpts.txt](runs/2026-11-09-earlier-reference/artifacts/report-excerpts.txt), line 26).
- Hardware: two AMD Radeon Pro V620 (gfx1030) (snapshot of 2026-11-10, after the runs: KVM guest, 16 vCPU, 46.5 GiB memory; how the GPUs are attached to it is not captured; the 2026-11-09 runs have no capture). All layers on the two GPUs (`--split-mode layer --tensor-split 1,1`).
- Slots: 4, with 49152 tokens of context per slot (`-np 4 -c 196608`).

### Launch

The rerun of this configuration (the matrix run, later than the runs of this entry) is in entry [0008](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/); its launcher is [start_server.sh](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/artifacts/start_server.sh) (parameterised copy; `--dry-run` prints the command). Recorded command line of that rerun ([cmdline.txt](../0008-flash-next-backends-compared/runs/2026-11-10-matrix-hip-sdma-off/artifacts/cmdline.txt), paths replaced by variables), shown with line breaks:

```
HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0 \
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --alias local-flash-next-iq3 -ngl 99 --split-mode layer --tensor-split 1,1 \
  --lazy-mode on --load-mode none --spec-type none \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

- `HSA_ENABLE_SDMA=0` disables the SDMA engine copy path of the ROCm runtime.
- `--lazy-mode on` memory-maps the per-layer token embedding table and reads it on demand. The resident set at the last sampler reading of the rerun was 8.90 GiB (9336720 kB).
- The core-file size limit was raised to unlimited before the rerun's launch (`ulimit -c unlimited`).
- The rerun bound the server to all interfaces (`0.0.0.0`); the launcher defaults to `localhost`.
- Aider: `aider-model-settings.yml` and `aider-command.txt` in the rerun's artifacts; the runner is the harness's `run_aider.sh`.
- The stall-isolation servers E2 and E2b used [launch.sh](runs/2026-11-09-stall-isolation-sdma-off/artifacts/launch.sh) with `EXTRA_ENV=HSA_ENABLE_SDMA=0` and the load loop [loadloop.sh](runs/2026-11-09-stall-isolation-sdma-off/artifacts/loadloop.sh); E2b also ran [cancel_pat.sh](runs/2026-11-09-stall-isolation-sdma-off/artifacts/cancel_pat.sh) beside it.

The earlier run used the same flags according to the quality report (lines 24 to 26, 109): `--split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none` on two GPUs, shared flags `-np 4 -c 196608`, q8_0 KV cache, flash attention, `--temp 0`, reasoning off, plus `HSA_ENABLE_SDMA=0`. The earlier run's own command line and launch invariants are held in [cmdline.txt](runs/2026-11-09-earlier-reference/artifacts/cmdline.txt) and [invariants.txt](runs/2026-11-09-earlier-reference/artifacts/invariants.txt); the two command lines were compared line by line (see that run's `run.md`, "Differences from procedure").

### Deviations from the harness description

- The OpenCode probe set was not run.
- The earlier run is recorded from its own analysis output, launch records and 55 per-exercise aider result files, with the quality report as secondary source: no raw client rows beyond start times, no single-stream cells, no environment capture. See the run's `run.md`.
- Cool-down and thermal guard as in the harness description. The start-to-start gap before the rerun's launch was 3 h 42 min 45 s; the guard margin at launch was 60.0 C.
- The guard thresholds in the harness's consolidated script match the original guard script called by the matrix launcher (15 C margin, 6 GiB memory, the same kernel-log pattern); that script is not in this repository (see [method/README.md](../../method/README.md)).
