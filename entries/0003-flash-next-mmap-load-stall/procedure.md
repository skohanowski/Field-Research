# Procedure

Commands to start the full-offload Flash-Next IQ3_XXS server under each load mode in this entry, and the client call that was measured. Paths, addresses and ports are variables. The server line is the same for all three; only the last flag differs.

Variables: `LLAMA_HIP_SRC` (llama.cpp HIP checkout with the build in `build/bin`), `MODEL_DIR` (directory holding the four IQ3_XXS shards), `BENCH_CONC` (the client script, not published), `RESULTS_DIR`.

## Default mmap load (formerly E0002 artifacts/launch-commands.txt)

Start with no `--load-mode` flag (the server log prints `load_mode = mmap`) and poll `/health` for up to 20 minutes. The command line was read from the process; no process environment was captured (`artifacts/launch-commands.txt`).

```
HIP_VISIBLE_DEVICES=0,1 LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin \
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --host localhost --port 8400 --alias local-flash-next \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on \
  -c 32768 -np 1 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --spec-type none \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

The Q3_K_XL start used the same line with the Q3_K_XL shards and `--fit on --fit-target 2048`; that line was reconstructed from a run report, not captured (`artifacts/launch-commands.txt`).

## Load mode none (formerly E0010 run 2026-11-08-cold-12k)

The line above with `--load-mode none` appended (`runs/2026-11-08-cold-12k-load-none/artifacts/cmdline.txt`; launcher copy `artifacts/start_server.sh`, parameterised, not the as-run script). Client, one call per seed 0, 1 and 2 (`artifacts/bench-commands.txt`):

```
python3 $BENCH_CONC --url http://localhost:8400 --tokenize-url http://localhost:8400/tokenize \
  --prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --cold --no-think --seed $SEED \
  --out $RESULTS_DIR/bench.jsonl
```

## Load mode dio (formerly E0011 procedure.md)

Method: [method/README.md](../../method/README.md).

### Configuration

- Model: Qwen3.8-Flash-Next, quantisation UD-IQ3_XXS, four GGUF shards, served under the alias `local-flash-next`. Shard sizes and hashes were not recorded for this run.
- Backend: llama.cpp HIP build, version string `b12190-f7591a6a0`, GNU 13.3.0 (`runs/2026-11-08-cold-12k-load-dio/artifacts/server.log:2`). The binary hash and a clean-tree statement were not recorded.
- Hardware: two AMD Radeon Pro V620 (gfx1030, 30704 MiB each), AMD Ryzen Threadripper PRO 3945WX, 8 generation and batch threads of 16 available (`server.log:5-8`).
- Placement: all 49 layers on the two GPUs (`-ngl 99 --split-mode layer --tensor-split 1,1`); the per-layer token embedding table (27465 MiB) is read lazily from the memory-mapped files (`--lazy-mode on`).
- Load mode: `--load-mode dio`.
- Slots: 1, with 32768 tokens of context (`-np 1 -c 32768`), no unified KV cache.

### Launch

Launcher: `runs/2026-11-08-cold-12k-load-dio/artifacts/start_server.sh` (parameterised copy; `--dry-run` prints the command). Recorded command line (`artifacts/cmdline.txt`, paths replaced by variables), shown with line breaks:

```
HIP_VISIBLE_DEVICES=0,1 \
$LLAMA_BIN_DIR/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --host $LOOPBACK --port 8400 --alias local-flash-next \
  -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on \
  -c 32768 -np 1 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --spec-type none \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4 \
  --load-mode dio
```

- `HIP_VISIBLE_DEVICES=0,1` and the library path are the only environment settings in the launcher text. `HSA_ENABLE_SDMA` is not set, so the runtime default applies; the server process environment was not captured.
- `--load-mode dio`: the mode name indicates direct I/O for the GPU-resident tensors; the loader source was not re-read. The embedding table remains a memory-mapped, lazily read buffer (`CPU_Mapped`) in this mode.
- `-cram 0` disables the server prompt cache (`artifacts/grep_lines.txt`: "prompt cache is disabled"); `--ctx-checkpoints 4` keeps up to four context checkpoints per slot.
- Client: `bench_conc.py` (not included), one call per seed with `--prompt-tokens 12000 --conc 1 --runs 1 --max-tokens 600 --cold --no-think` (`artifacts/bench-commands.txt`). One 16-token warm-up request precedes seed 0 (`artifacts/warmup.json`).

### Deviations from the method

- One slot of 32768 tokens instead of 4 slots of 49152 . The `--host` is a loopback address and the alias is `local-flash-next`.
- Only `single12k_cold` was run. `single12k_warm`, `x4_cold`, `x4_warm`, `aider_polyglot_subset60` and `opencode_probes` are `not-run`.
- Guard and cool-down as in the method: the guard passed before launch (margin 68.0 C) and before each seed (66.0, 62.0 and 60.0 C); the launch followed the previous server start by 907.7 s (launch epochs 1794169710.9 and 1794170618.5, the former from the preceding run's `launch_epoch.txt`, not copied) (`artifacts/guard_before.txt`, `artifacts/guard_runs.txt`, `artifacts/launch_epoch.txt`).
- No cache drop is recorded before the launch. The preceding server start (`--load-mode none`, [2026-11-08-cold-12k-load-none](runs/2026-11-08-cold-12k-load-none/run.md)) had loaded the same files, and 41.9 GiB was cached at launch (`artifacts/meminfo_at_launch.txt:3`).
