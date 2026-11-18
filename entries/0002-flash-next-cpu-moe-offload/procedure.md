# Procedure

Commands and settings for the three configurations in this entry, one section each. Paths and hosts are variables: `LLAMA_SRC` is the llama.cpp checkout with the HIP build, `MODEL_DIR` the model folder, `BIND_HOST` the listen address. The measurement conventions are in [method/README.md](../../method/README.md). Times are UTC.

## q3kxl-n8: UD-Q3_K_XL, 8 CPU MoE layers (formerly E0003 procedure.md)

Only the `single12k_cold` cell was run.

### Configuration

- Model: Qwen3.8-Flash-Next, quantisation UD-Q3_K_XL, four GGUF shards (10946618, 49742117248, 10911746208 and 28800138432 bytes; 89464948506 bytes in total), served under the alias `local-flash-next`. File hashes were not computed.
- Backend: llama.cpp HIP build, source commit `f7591a6a01f9273de03331732bdc0b39721168be`, server version string `b12190-f7591a6a0`. The working-tree state and the binary hash were not recorded.
- Hardware: two AMD Radeon Pro V620, 46 GiB of memory ([hardware/v620x2-vm.md](../../hardware/v620x2-vm.md); the CPU model is not recorded for this run). All layers requested on the GPUs (`-ngl 99 --split-mode layer --tensor-split 1,1`), with the expert tensors of the first 8 layers kept on the CPU (`--n-cpu-moe 8`).
- Load: default memory-mapped load with `--lazy-mode on`. The loader warns that tensor overrides to CPU are used with mmap enabled and suggests `--load-mode none` (`runs/2026-11-07-cold-12k/artifacts/server.log:5`).
- Speculative decoding: none (`--spec-type none`; no draft model).
- Slots and context: one slot of 32768 tokens (`-np 1 -c 32768`).
- `--fit on --fit-target 2048` is on the command line. With `-ngl 99` set explicitly the fit step does nothing: the first start logged `failed to fit params to free device memory: n_gpu_layers already set by user to 99, abort` (`runs/2026-11-07-cold-12k/artifacts/start1-server.log:5`). The second start's log (default verbosity) holds no fit report.

### Launch

Launcher: `runs/2026-11-07-cold-12k/artifacts/start_server.sh` (parameterised copy; `--dry-run` prints the command). Recorded command line (`runs/2026-11-07-cold-12k/artifacts/cmdline.txt`, paths replaced by variables), shown with line breaks:

```
HIP_VISIBLE_DEVICES=0,1 LD_LIBRARY_PATH=$LLAMA_SRC/build/bin \
$LLAMA_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-Q3_K_XL-00001-of-00004.gguf \
  --host $BIND_HOST --port 8400 --alias local-flash-next \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --fit on --fit-target 2048 \
  -c 32768 -np 1 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --spec-type none \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 \
  --n-cpu-moe 8
```

- `--no-cache-idle-slots -cram 0 --ctx-checkpoints 4` limit host memory use of the prompt cache on a machine with 46 GiB of memory.
- Default verbosity (no `-lv 4`): the server log holds no tensor-placement lines.
- The command line is from the run's printed report, not from a saved cmdline file; `/props` of the running server (`runs/2026-11-07-cold-12k/artifacts/props.json`) agrees with it on alias, context, slot count, temperature, reasoning format and build.
- Client: `bench_conc.py` (not included), `--conc 1`, cold mode (a unique nonce at the start of each prompt, prompt cache off), a 12000-token target (12002 by the server's tokenizer for the prompt body), temperature 0, reasoning off, 600 maximum tokens, one call per seed with seeds 0, 1 and 2.

### Deviations from the method

- One slot of 32768 tokens instead of 4 slots of 49152 tokens.
- Only `single12k_cold`; warm cells, four-stream cells, aider and the OpenCode probes were not run.
- Reasoning off, temperature 0 and 600 maximum tokens as in the method; all three runs ended on a natural stop before 600 tokens.
- The 900 s start-to-start rule and the per-seed thermal guard are not evidenced in the retained files; the guard output after the server stopped is `runs/2026-11-07-cold-12k/artifacts/guard_final.txt`.
- The measured start followed a stalled first start of the same model on the same GPUs. The two launches are 30 min 56 s apart (`runs/2026-11-07-cold-12k/artifacts/start-times.txt`); the stop time of the first start is bounded only by the file time of its kernel-log dump (about 22:21).

## xxs-n8: UD-IQ3_XXS, 8 CPU MoE layers (formerly E0006 procedure.md)

Three servers, one per cell (the cells differ in context and slots only).

### Configuration

- Model: Qwen3.8-Flash-Next, quantisation UD-IQ3_XXS, four GGUF shards (77.87 GiB in total, 3.78 bits per weight, 176.94 B parameters, `runs/2026-11-08-three-suites/artifacts/S1_cold12k/server-log-excerpt.txt`), served under the alias `local-flash-next`. Shard sizes and hashes were not recorded.
- Backend: llama.cpp HIP build, source commit `f7591a6a01f9273de03331732bdc0b39721168be`, server version string `0.9.0-dev (build 12190, commit f7591a6a0)`, compiled with GNU 13.3.0. Binary hash not recorded.
- Hardware: two AMD Radeon Pro V620 (30704 MiB each), AMD Ryzen Threadripper PRO 3945WX, 16 threads visible, 47593 MiB host memory visible ([hardware/v620x2-vm.md](../../hardware/v620x2-vm.md)). The model is split by layer across the two GPUs (`--split-mode layer --tensor-split 1,1`); all 49 layers are offloaded (`-ngl 99`) and the expert tensors of 8 layers are kept in host memory (`--n-cpu-moe 8`).
- Load: default mmap load mode with `--lazy-mode on`; the 27465 MiB per-layer token embedding table stays memory-mapped in host memory and is read on demand.
- Speculative decoding off (`--spec-type none`). SDMA at its default: the launcher exports only `LD_LIBRARY_PATH` and `HIP_VISIBLE_DEVICES`, and the recorded command lines carry arguments only. The process environment was not captured.
- Slots and context per cell: 1 slot with 32768 tokens, 1 slot with 98304 tokens, and 2 slots with 196608 tokens (`--kv-unified`).

### Launch

Launcher: `runs/2026-11-08-three-suites/artifacts/start_server.sh` (parameterised copy; `--dry-run` prints the command). Recorded command line of the first server (`runs/2026-11-08-three-suites/artifacts/S1_cold12k/cmdline.txt`, paths replaced by variables), shown with line breaks:

```
HIP_VISIBLE_DEVICES=0,1 LD_LIBRARY_PATH=$LLAMA_SRC/build/bin \
$LLAMA_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --host $BIND_HOST --port 8400 --alias local-flash-next \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on \
  -c 32768 -np 1 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --spec-type none \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 \
  -lv 4 --n-cpu-moe 8
```

- The servers listened on the loopback address; the stored files write it as `localhost`.
- The other two servers differ only in `-c 98304 -np 1`, and `-c 196608 -np 2 --kv-unified` (`runs/2026-11-08-three-suites/artifacts/S2_cold78k/cmdline.txt`, `runs/2026-11-08-three-suites/artifacts/S3_overlap2x40k/cmdline.txt`).
- `--n-cpu-moe 8` keeps the expert tensors of eight layers in host memory. A start without it was not healthy after 10.6 minutes and was stopped (entry [0003](../0003-flash-next-mmap-load-stall/README.md)).
- `--lazy-mode on` memory-maps the embedding table and reads it on demand. With mmap and a tensor override the log warns that `--load-mode none` is faster (server log, not copied).
- `-lv 4` prints the tensor placement lines kept in `placement_extract.txt`. The log records a memory-fit step that left all parameters unchanged (`runs/2026-11-08-three-suites/artifacts/S1_cold12k/placement_extract.txt:3-6`).
- Before each launch the launcher refused to start if another `llama-server` ran, if fewer than 900 s had passed since the previous start, or if the thermal guard failed.
- Health: `/health` was polled every 10 s until it returned 200. The poller's default abort threshold on kernel SVM failure messages (100) was passed in each start; it was resumed with the threshold raised (`runs/2026-11-08-three-suites/artifacts/S1_cold12k/health_poll.log:15`), so no start was stopped on it.

### Cells

- `single12k_cold`: `bench_conc.py --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --cold --no-think --seed {0,1,2}`, one client call per seed, 16-token warm-up request before seed 0.
- `single78k_cold` (not defined by the method): as above with `--prompt-tokens 78000`.
- `interference_2x40k_cold` (not defined by the method): `--prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token --seed {0,1}`; the second request starts when the first emits its first token. Overlap decode rate is the first stream's decode rate over the window in which the second stream prefills.
- Medians are over all rows of a cold cell.

### Deviations from the method

- Slots and context: 1 slot of 32768 or 98304 tokens, or 2 slots with 196608 tokens (`--kv-unified`), instead of 4 slots of 49152 tokens. `/props` at each start reported the slot count and context used (`runs/2026-11-08-three-suites/artifacts/S*/invariants.txt`).
- The warm and four-stream cells, the aider cell and the OpenCode probes were not run.
- The cool-down rule (900 s start to start) was met: starts at 02:07:41, 02:22:46 and 02:38:34.
- The guard output was recorded before every launch and seed (`runs/2026-11-08-three-suites/artifacts/S*/guard_runs.txt`); the smallest margin was 58.0 C, against the method's minimum of 15 C. The guard script of the run is not stored here; [method/thermal_guard.sh](../../method/thermal_guard.sh) has the same output format.
- The 78k and interference cells are additions with no method definition.

## xxs-n4: UD-IQ3_XXS, 4 CPU MoE layers (formerly E0009 procedure.md)

One server, one slot; the single-stream cold cell plus an exact-prompt repeat.

### Configuration

- Model: Qwen3.8-Flash-Next, quantisation UD-IQ3_XXS, four GGUF shards, 77.87 GiB (3.78 bits per weight).
- Engine and backend: llama.cpp HIP (ROCm) build, source commit `f7591a6a01f9273de03331732bdc0b39721168be`, server build 12190.
- Hardware: two AMD Radeon Pro V620 (30704 MiB each) and an AMD Ryzen Threadripper PRO 3945WX; the run's environment is documented in `runs/2026-11-08-cold-12k/environment.md`.
- What is loaded where:
  - `-ngl 99 --split-mode layer --tensor-split 1,1`: all layers offloaded, split evenly over the two GPUs.
  - `--n-cpu-moe 4`: the MoE expert tensors of four layers stay in host memory (a 3850.00 MiB host buffer in the load log).
  - Load mode `mmap` (the default); `--lazy-mode on`: the 27465.95 MiB `per_layer_token_embd.weight` table is memory-mapped on the host and read on demand.
  - `HSA_ENABLE_SDMA` left at the default (SDMA on); the launcher does not set it. The SDMA-off counterpart of a different (full-offload) configuration is in entry [0007](../0007-flash-next-hip-sdma/README.md).
  - No speculative decoding (`--spec-type none`).
- Fixed, not splitting the configuration: q8_0 KV cache, flash attention on, `-b 4096 -ub 1024`, `-t 8 -tb 8`, `--no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift`, reasoning off, `--temp 0`.
- Slots and context: `-np 1 -c 32768`.

### Launch

```
export LD_LIBRARY_PATH=$LLAMA_SRC/build/bin:$LD_LIBRARY_PATH
export HIP_VISIBLE_DEVICES=0,1
$LLAMA_SRC/build/bin/llama-server -m $MODEL_DIR/flash-next/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --host $BIND_HOST --port 8400 --alias local-flash-next \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on \
  -c 32768 -np 1 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --spec-type none \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 \
  -lv 4 --n-cpu-moe 4
```

`runs/2026-11-08-cold-12k/artifacts/launch.sh` wraps this with a start-to-start gap check (900 s) and records the launch state. It is a parameterised copy, not the as-run script. After launch, `/health` is polled every 10 s until it returns 200.

### Measurement

The single-stream cold cell: 12000-token prompts (12064 to 12068 tokens as tokenised by the server), up to 600 output tokens, temperature 0, reasoning off, seeds 0, 1 and 2, one client call per seed (`runs/2026-11-08-cold-12k/artifacts/bench-commands.txt`). A thermal and memory guard runs before the launch and before each seed.

### Deviations from the method

- One slot of 32768 tokens in place of four slots of 49152 tokens.
- Only the single-stream cold cell was run. The warm, four-stream, aider and OpenCode cells were not run.
- An exact repeat of seed 0 was sent after seed 0 (recorded as a separate row, `single12k_exact_repeat`).

## Out-of-memory starts of UD-Q3_K_XL (different setup)

Two starts on 2026-11-09 used another llama.cpp source commit (`6ef57cca0890d25e883a918bfc047ce42743434f`), `--load-mode none`, four slots of 49152 tokens (`-np 4 -c 196608`) and `--n-cpu-moe 6` (launched 08:17:34) and `--n-cpu-moe 8` (launched 08:32:41). The command line (with `--n-cpu-moe <6|8>`, `--alias local-flash-next-q3`, `-b 4096`) and the failure lines are in `runs/2026-11-07-cold-12k/artifacts/other-setup-oom.txt`, which is the only record; no launcher script was kept.
