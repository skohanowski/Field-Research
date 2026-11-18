# Procedure

How each configuration of this entry was launched, one section per configuration. Paths and ports are variables; `<gpu-id>`, `$MODEL_DIR` and `$LLAMA_SRC` stand for the local values. The launchers named below are parameterised reconstructions of the recorded command lines, not the scripts that ran. The benchmark client, the thermal publisher and the original guard script are not included, so the timed cells cannot be repeated from this folder alone. Cell names are explained in [method/README.md](../../method/README.md).

## plain: no speculation (formerly E0004)

Method: [method/README.md](../../method/README.md). The runs of this configuration follow it only in part; the deviations are listed at the end.

### Configuration

- Model: Qwen3.8-27B, quantisation UD-Q4_K_XL (`Qwen3.8-27B-UD-Q4_K_XL.gguf`, 16.34 GiB and 27.32 B parameters as printed by llama-bench; sha256 `3f227079003add2511437e5b1e94812e363385225bf6a9b47b0054a72bc8b01e`, recorded in `runs/2026-11-08-78k/artifacts/binary-and-model.txt`). Multimodal projector `mmproj-F16.gguf`, loaded to host memory (`--no-mmproj-offload`).
- Backend: llama.cpp HIP build, upstream checkout `186eab1cb` plus one local commit, HEAD `70cf1e718b0e10576a474d03779f989635f30975` (server build string `b12162-70cf1e718`), `llama-server` sha256 `1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf`, identical in all three runs.
- Hardware: AMD Radeon Pro V620 (gfx1030, 30704 MiB). Exactly one card is visible to the server (selected with `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES`): the card at PCI 02:00.0 in the first two runs, the one at 01:00.0 in the third. The machine holds two such cards.
- Offload: all layers on the one card (`-ngl 99`); multimodal projector on the host.
- Speculative decoding: none (`--spec-type none`).
- KV cache: unified, q8_0 keys and values, flash attention requested (`--flash-attn on`), `-fit off`.
- Reasoning off (`--reasoning off --reasoning-budget 0`); sampling defaults `--temp 0.2 --top-p 0.8 --top-k 20 --min-p 0.0 --repeat-penalty 1.0` with benchmark requests at temperature 0 (the client default).

Cells inside the configuration: slots (`-np` 1 and 3), total context (`-c` 98304, 196608 and 294912), cache-checkpoint count and host cache size.

### Launch

`runs/2026-11-07-single-stream-plain/artifacts/start_server.sh` (identical copies in the other runs) is a parameterised reconstruction; `--dry-run` prints the command. Recorded command line of the first run (`runs/2026-11-07-single-stream-plain/artifacts/cmdline.txt`), with line breaks:

```
HIP_VISIBLE_DEVICES=<gpu-id> ROCR_VISIBLE_DEVICES=<gpu-id> \
$LLAMA_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf \
  -ngl 99 -c 196608 --kv-unified --no-cache-idle-slots -np 1 \
  --cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on -fit off \
  --spec-type none --spec-draft-n-max 3 \
  --mmproj $MODEL_DIR/mmproj-F16.gguf --no-mmproj-offload \
  --ctx-checkpoints 8 --slot-prompt-similarity 0.7 -cram 16384 --no-context-shift \
  --jinja --reasoning off --reasoning-budget 0 \
  --temp 0.2 --top-p 0.8 --top-k 20 --min-p 0.0 --repeat-penalty 1.0 \
  -t 8 -tb 8 --host localhost --port 8102
```

The environment prefix is taken from the launching wrapper (outside the run folders); only the third run recorded the server's process environment (`runs/2026-11-08-gpu0-suite-plain/artifacts/server-env.txt`). Per-run values:

| Run | Card | `-np` | `-c` | `--ctx-checkpoints` | `-cram` | Other differences |
|---|---|---|---|---|---|---|
| 2026-11-07-single-stream-plain | PCI 02:00.0 | 1 | 196608 | 8 | 16384 | none |
| 2026-11-08-78k | PCI 02:00.0 | 1 | 98304 | 8 | 16384 | none |
| 2026-11-08-gpu0-suite-plain | PCI 01:00.0 | 3 | 294912 | 4 | 8192 | no `--slot-prompt-similarity`; `--presence-penalty 0.0 --frequency-penalty 0.0`; `--spec-draft-n-max 4`; port 11435 |

The llama-bench reference of the first run used the same checkout's build string (`70cf1e718`, 12162) with `-ngl 99 -p 512,4096 -n 128 -t 8` and none of the server's other flags.

### Deviations from the method

- Slots and context: the method compares 4 slots of 49152 tokens; these runs use 1 or 3 slots with the contexts above. Results are not comparable with other entries and configurations in the cells that depend on slot layout.
- Cells: only `single12k_cold` matches a method cell, and in the third run with a 400-token output limit instead of 600. The four-stream cells are replaced by three-stream cells (`x3_cold`, `x3_warm`, two measured runs); `single78k_cold` and `interference_2x40k_cold` are not defined in the protocol. `single12k_warm`, `x4_cold`, `x4_warm`, the aider cell and the OpenCode probes were not run.
- Seeds: three requests per single-stream cell, each a different prompt; the warm three-stream cell has one primer run and two measured runs.
- Thermal guard and start-to-start gap: a guard reading precedes each launch and cell in the logs (`artifacts/guard.txt`, `artifacts/suite.log`); the 900 s rule is enforced by the launching wrappers according to their source and was not re-verified from the run folders. The guard script and the wrappers are not part of this repository.
- Environment capture: none for any run.

## mtp: MTP with the vision projector loaded (formerly E0005)

Method: [method/README.md](../../method/README.md). Times are UTC.

### Configuration

- Model: Qwen3.8-27B, quantisation UD-Q4_K_XL, one GGUF file of 17559178144 bytes (`runs/2026-11-07-single-stream-mtp/artifacts/device-lines.txt`). SHA-256 `3f227079003add2511437e5b1e94812e363385225bf6a9b47b0054a72bc8b01e`, recorded in the second run only (`runs/2026-11-08-interference-and-78k/artifacts/build-and-model.txt`). The multimodal projector `mmproj-F16.gguf` is loaded on every launch and kept in host memory (`--no-mmproj-offload`); its size and hash are not recorded.
- Backend: llama.cpp HIP build, source commit `70cf1e718b0e10576a474d03779f989635f30975` (upstream `186eab1cb` plus one local patch commit), server version string `b12162-70cf1e718`, binary SHA-256 `1bbc6b98f3f4d402090e6c1465e59962a5cb3bd5500455e258976ec7c169adcf`, clean source tree and binary newer than the commit at every launch (`artifacts/*/invariants.txt` of each run). The same build serves every run.
- Hardware: one AMD Radeon Pro V620 (gfx1030, 30704 MiB) per server, selected by setting `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES` to the card's runtime identifier, so that the server log shows one ROCm device. Runs 1 and 2 use the card at bus address 0000:02:00.0, run 3 the card at 0000:01:00.0.
- Load: all layers on the card (`-ngl 99`), q8_0 K and V cache, flash attention on, `--kv-unified`, `--no-cache-idle-slots`, `-fit off`, `--no-context-shift`, `--jinja`, `--reasoning off --reasoning-budget 0`, `-t 8 -tb 8`.
- Speculative decoding: `--spec-type draft-mtp --spec-draft-n-max <2 or 3>`. The server `/props` reports `speculative.types=none` for these servers, so the mode is confirmed from the command line, the log line "creating MTP draft context" and `draft_n` above zero in every row.
- Slots, context, batch and draft count by cell:

| Run | Cell | `-np` | `-c` | drafts | batch flags | `-cram` | `--ctx-checkpoints` |
|---|---|---|---|---|---|---|---|
| 1 | B | 1 | 196608 | 3 | default | 16384 | 8 |
| 1 | C | 1 | 196608 | 3 | `-b 4096 -ub 1024` | 16384 | 8 |
| 2 | I1 | 2 | 196608 | 2 | default | 0 | 8 |
| 2 | I2 | 2 | 196608 | 2 | `-b 4096 -ub 1024` | 0 | 8 |
| 2 | I3 | 2 | 196608 | 3 | default | 0 | 8 |
| 2 | I4 | 2 | 196608 | 3 | `-b 4096 -ub 1024` | 0 | 8 |
| 2 | L2 | 1 | 98304 | 3 | `-b 4096 -ub 1024` | 16384 | 8 |
| 3 | B (suite) | 3 | 196608 | 3 | `-b 4096 -ub 1024` | 8192 | 4 |

The suite launch of run 3 also sets `--presence-penalty 0.0 --frequency-penalty 0.0`, omits `--slot-prompt-similarity` and listens on port 11435; the other launches set `--slot-prompt-similarity 0.7` and listen on port 8102. The server log of the two- and three-slot launches reports `n_ctx_slot = 196608` with `kv_unified = 'true'` (`artifacts/*/invariants.txt`, `artifacts/B/invariants.txt`).

### Launch

Launcher: `runs/<run>/artifacts/launch.sh` (identical in the three runs; `--dry-run` prints the command line). It is a parameterised copy of the recorded command lines, not the wrapper that ran. The wrappers that ran took the flag line from other scripts at run time, refused to start while another `llama-server` ran, enforced a gap of at least 900 s since the previous server start, ran the thermal guard, started the server detached, polled `/health` and ran the launch invariants. Recorded command line of cell B (paths as variables, shown with line breaks):

```
HIP_VISIBLE_DEVICES=$GPU_UUID ROCR_VISIBLE_DEVICES=$GPU_UUID \
$LLAMA_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf -ngl 99 -c 196608 \
  --kv-unified --no-cache-idle-slots -np 1 --cache-type-k q8_0 --cache-type-v q8_0 \
  --flash-attn on -fit off --spec-type draft-mtp --spec-draft-n-max 3 \
  --mmproj $MODEL_DIR/mmproj-F16.gguf --no-mmproj-offload --ctx-checkpoints 8 \
  --slot-prompt-similarity 0.7 -cram 16384 --no-context-shift --jinja --reasoning off \
  --reasoning-budget 0 --temp 0.2 --top-p 0.8 --top-k 20 --min-p 0.0 --repeat-penalty 1.0 \
  -t 8 -tb 8 --host $HOST --port 8102
```

- `--mmproj ... --no-mmproj-offload` loads the vision projector into host memory. It is the only load-affecting flag that distinguishes this configuration from the no-projector configuration below, which omits it.
- `--temp 0.2 --top-p 0.8 --top-k 20` are server defaults. The benchmark client sends `temperature` 0 with every request (client option default; no override in any recorded call), so timed requests are greedy.
- The exact command line of every cell is in `runs/<run>/artifacts/<cell>/cmdline.txt` (`artifacts/B/cmdline.txt` in run 3).

Client calls (the benchmark client `bench_conc.py` is not included):

| Run | Cell | Call |
|---|---|---|
| 1 | `single12k_cold` | After one 16-token warm-up request: one call per seed 0, 1, 2, `--conc 1 --runs 1 --prompt-tokens 12000 --max-tokens 600 --cold --no-think`, thermal snapshot and guard before each call. |
| 2 | `interference_2x40k_cold` | One call per seed 0 and 1, `--prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token` (stream 2 starts when stream 1 emits its first token). No `--no-think`. |
| 2 | `single78k_cold` | One call per seed 0, 1, 2, `--prompt-tokens 78000 --conc 1 --runs 1 --max-tokens 600 --cold --no-think`. |
| 3 | `single12k_cold` (S1) | `--prompt-tokens 12000 --conc 1 --runs 3 --max-tokens 400 --cold`. |
| 3 | `x3_cold` (S2) | `--prompt-tokens 12000 --conc 3 --runs 2 --max-tokens 400 --cold`. |
| 3 | `x3_warm` (S3) | `--prompt-tokens 12000 --conc 3 --runs 3 --warm`; run 0 primes the cache and is excluded; output limit at the client default of 400 tokens. |
| 3 | `interference_2x40k_cold` (S4) | `--prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token`. |
| 3 | `x2_cold` (S5) | `--prompt-tokens 12000 --conc 2 --runs 2 --max-tokens 400 --cold`. |

Prompts are built from a frozen corpus of four source files, sized with the server's tokenizer endpoint and a nonce at the start of the prompt for cold cells (client log: `est/real tokens=12002` for the 12k prompts). The server counted 12064 to 12073 prompt tokens per 12k request, 40341 and 40348 per 40k request, and 77501 to 77504 per 78k request (`prompt_n` in the rows).

### Deviations from the method

- **Slots and context.** The method compares 4 slots of 49152 tokens. This configuration ran 1, 2 or 3 slots in one shared pool of 196608 or 98304 tokens, so the comparability rule on slots and context per slot does not hold against the other configurations.
- **Temperature at the server.** The method checks `/props` for temperature 0. These servers report 0.2 (`temp=0.2` in `artifacts/*/invariants.txt`); each timed request sends 0.
- **Output limits.** 600 tokens for the 12k and 78k single-stream cells of runs 1 and 2, 400 for the suite, 1500 for the overlap cells. Most suite rows end at the limit.
- **Cells.** `single12k_cold` is run as defined, except for the output limit in run 3. `single12k_warm`, `x4_cold`, `x4_warm`, aider and OpenCode were not run. `x2_cold`, `x3_cold`, `x3_warm`, `interference_2x40k_cold` and `single78k_cold` are local cells outside the protocol.
- **Reasoning.** `--no-think` was passed in the single-stream cells of runs 1 and 2 but not in the overlap cells or the suite; the server runs with reasoning off in every case and every row has zero reasoning chunks.
- **Cool-down.** Servers were started at least 900 s apart, counting starts of other configurations of the same model run in between (previous start times in the run notes). The rule is a minimum gap between starts; idle time and temperature before a start are not checked.
- **Thermal guard.** Run before each launch and each client call. The smallest margin printed was 44.0 C in run 1, 42.0 C in run 2 and 30.0 C (before cell S5, from the cool-down wait) in run 3, against a threshold of 15 C.
- **Verification.** No result has been verified by a second party; see the method page.

## mtp-no-projector: MTP without the projector, four slots (formerly E0013)

Method: [method/README.md](../../method/README.md).

### Configuration

- Model: Qwen3.8-27B, quantisation UD-Q4_K_XL, one GGUF file of 17559178144 bytes, served under the alias `local-qwen-27b`. No multimodal projector is loaded.
- Backend: llama.cpp HIP build, source commit `6ef57cca0890d25e883a918bfc047ce42743434f`, clean working tree at launch, server version string `b12191-6ef57cca0`, binary sha256 `9f0a8c1da76e9b36a4e85e2a5fe65a10ab7c20ba58621c8f6c20a1bf46bcc0d3`. The same binary serves the Flash-Next runs of the same day (entries 0007 and 0008).
- Hardware: one AMD Radeon Pro V620 (30704 MiB), the second of two installed cards, selected with `HIP_VISIBLE_DEVICES=1`. All 66 layers are offloaded to it (`-ngl 99`); 682 MiB of tensors stay in host memory as a mapped buffer.
- Speculative decoding: MTP (`--spec-type draft-mtp`) with at most 3 drafted tokens (`--spec-draft-n-max 3`). `-fit off` disables automatic fitting of the load to free memory.
- Slots: 4, with 49152 tokens of context per slot (`-np 4 -c 196608`, no `--kv-unified`). KV cache q8_0.
- Sampling: temperature 0 (`--temp 0`), reasoning off.

### Launch

Launcher: `runs/2026-11-09-arm-a27/artifacts/start_server.sh` (parameterised copy; `--dry-run` prints the command). Recorded command line (`artifacts/cmdline.txt`, paths replaced by variables), shown with line breaks:

```
HIP_VISIBLE_DEVICES=1 \
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf \
  --alias local-qwen-27b -ngl 99 -fit off --spec-type draft-mtp --spec-draft-n-max 3 \
  --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift \
  --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

- `--spec-type draft-mtp` creates an MTP draft context against the target model (the server log shows a second context with a 768 MiB KV cache on the same card).
- `-ngl 99 -fit off` is a full offload with no fitting step; the card showed 27659 MB in use at the sampler's last reading, on a 30704 MiB card.
- `--no-cache-idle-slots -cram 0 --ctx-checkpoints 4` and the remaining common flags are the set shared with the Flash-Next runs of entries 0007 and 0008.
- The server was bound to all interfaces (`--host 0.0.0.0`); the launcher defaults to `localhost`.
- Aider: `runs/2026-11-09-arm-a27/artifacts/aider-model-settings.yml` and `aider-command.txt`; the runner is the method's `run_aider.sh`.
- Four-stream client calls: `artifacts/bench-commands.txt`.

### Deviations from the method

- The single-stream cells and the OpenCode probe cell are not run (no data).
- The aider cell was stopped by a wall-clock cap at 59 of 60 exercises.
- One GPU rather than the two used by the Flash-Next runs. This is part of the configuration here.
- The start-to-start gap before launch and the thermal-guard thresholds in force are not recorded for this run; guard readings are in `artifacts/health-thermal.txt`.
- The benchmark client, the thermal publisher and the original guard script are not in this repository; see the method.
