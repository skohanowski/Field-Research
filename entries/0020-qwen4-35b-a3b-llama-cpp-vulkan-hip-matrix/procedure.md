# Procedure

One section per configuration, in the order they ran. Everything here is a description of what the operators did by hand with the 2026-12-06 harness, which is not in this repository: the harness scripts (`start_fn_vulkan.sh`, `cells_fn.sh`, `wait_fn.sh`, `guard_fn.sh`, `sampler_fn.sh`, `count_requests.sh`, `fit_verdict.py`), the benchmark client `bench_conc.py` and the thermal publisher are not included, so the cells cannot be repeated from this folder alone. [method/README.md](../../method/README.md) has consolidated, parameterised copies of the cell and aider scripts, which are not the as-run ones. Paths are variables: set `LLAMA_VK_OLD_SRC`, `LLAMA_VK_SRC`, `LLAMA_HIP_SRC`, `MODELS`, `FN_MODELS`, `RUN_DIR`, `BENCH_CONC` and `AIDER_SUBSET` for your machine. The aider model-settings and the shard hashes are in [artifacts/](artifacts/); each run's `artifacts/cmdline.txt`, `cells/bench_cmds.txt` and `aider/command.txt` hold the recorded command lines with local paths replaced by placeholders.

Common to all seven launches:

- Hardware: two V620 (gfx1030) in a KVM guest ([hardware/v620x2-vm.md](../../hardware/v620x2-vm.md)), GPU ECC off, kernel booted with `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000`. The production Flash-Next server on the rig was stopped for the runs; test servers listened on port 8401.
- Models: Qwen4-35B-A3B from `unsloth/Qwen4-35B-A3B-GGUF` revision `85a51187d937d87d799be9a10fa30732ee31432c`, UD-Q4_K_XL and UD-Q5_K_XL (two shards each), each shard's sha256 compared with the Hugging Face LFS oid before the runs ([artifacts/VERIFY.md](artifacts/VERIFY.md), Qwen4 shards only); the Flash-Next control is UD-IQ3_XXS, four shards, the files of entry 0016's M2.
- Server command line, shown with line breaks (the Flash-Next flags of 0016's M runs, unchanged):

```
$ENV_PREFIX $LLAMA_SRC/build/bin/llama-server -m $MODEL_DIR/<first shard>.gguf --alias $ALIAS \
  $DEV_FLAG -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type none \
  --host localhost --port 8401 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on \
  --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja \
  --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

  Vulkan arms: `ENV_PREFIX="GGML_VK_VISIBLE_DEVICES=0,1"`, `DEV_FLAG="-dev Vulkan0,Vulkan1"`. HIP arms: `ENV_PREFIX="HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0"` and no `DEV_FLAG`. The launcher refuses to start a second server and checks the process list against `cmdline.txt` after launch.
- Sequence per arm (by hand, in this order): start `amd-smi monitor -p -t -u -m -v -w 5 --csv > amdsmi.csv` (with `PYTHONUNBUFFERED=1` where noted in a run's `artifacts/RESULT.md`) a few seconds before the launch; launch; poll `/health` every 10 s up to 1,200 s; capture the environment with `tools/capture_environment.sh`; fit verdict after load; warm-up request (16 tokens) and the four timed cells; request count against the server log (36 expected); aider subset with a 10,800 s cap; peer-traffic check over the aider window; fit verdict at the end; guard check since launch; stop the server and telemetry.
- Timed cells, each one `bench_conc.py` call per seed (all with `--prompt-tokens 12000 --no-think`, URL `http://localhost:8401`): single stream `--conc 1 --runs 1 --max-tokens 600`, `--cold` seeds 0 to 2 and `--warm` seeds 0 to 3 (seed 0 primes the cache and is excluded); four streams `--conc 4 --runs 1 --max-tokens 400`, `--cold` seeds 0 to 2 and `--warm` seeds 0 to 3.
- Aider: `docker run --rm --network host --memory=12g --memory-swap=12g` of the `aider-benchmark` image with `OPENAI_API_BASE=http://localhost:8401/v1`, the 60-exercise subset mounted read-only, the run's model-settings file mounted read-only (`edit_format: whole`, `use_repo_map: false`, `use_temperature: 0.0`, `streaming: false`, `use_system_prompt: true`, `reminder: user`), and inside `./benchmark/benchmark.py /results/run --model openai/$ALIAS --edit-format whole --tries 2 --threads 4 --exercises-dir polyglot-subset60 --read-model-settings /cfg/model-settings.yml --new`, then `--stats` to `stats.txt`. Started detached under `timeout -k 30 10800`, with `--cidfile` added to 0016's command.
- Figures: computed by the operators by hand from the files, then recomputed by a second agent (definitions in each run's `artifacts/verification.md`).
- Launch gate: the harness refused a start less than 900 s after the previous start (all arms satisfied it); the plan's 600 s idle after the previous stop was not waited for in any of V1 to H3 (V1 launched under 2 minutes after the production server stopped; see the README).

## Q1: Qwen4 UD-Q4_K_XL, old Vulkan build (failed)

- Alias `local-qwen4-35b-a3b-q4kxl-vulkan`; binary `$LLAMA_VK_OLD_SRC/build/bin/llama-server`, commit `6ef57cca0890d25e883a918bfc047ce42743434f` (b12191), sha256 `8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e`, the build of 0016's M runs; Vulkan settings as above.
- The production server was stopped, the launcher started the server at 2026-12-06T20:32:17Z, the server log ends with the load error, and the launcher exited rc 13 (expected one llama-server, found none). No other step ran. The production server was restarted afterwards.

## V1: Qwen4 UD-Q4_K_XL, Vulkan, upstream b13035

- Alias `local-qwen4-35b-a3b-q4kxl-vulkan`; binary `$LLAMA_VK_SRC/build/bin/llama-server`, commit `8e821c7292c94a291e9b8e8ae4b4bf0debcb0e5b` (b13035), sha256 `77a66556a105024e0330650526d40adbd27d44b204d461239dcfd672674efb1c`; Release build with `GGML_VULKAN=ON`, `GGML_NATIVE=ON` (read from the build directory's CMake cache after the runs; the build commands were not recorded; the cited cache lines are in [artifacts/cmake_cache_excerpt.txt](artifacts/cmake_cache_excerpt.txt)).
- Vulkan settings as above; sequence as above; launch 2026-12-06T21:55:50Z.

## V2: Flash-Next UD-IQ3_XXS control, Vulkan, upstream b13035

- Alias `local-flash-next-iq3-vulkan`; same binary as V1; model `$FN_MODELS/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf`; launch 2026-12-06T22:55:10Z. The four timed cells ran as one detached bash loop.

## V3: Qwen4 UD-Q5_K_XL, Vulkan, upstream b13035

- Alias `local-qwen4-35b-a3b-q5kxl-vulkan`; same binary as V1; launch 2026-12-07T00:47:50Z. Telemetry was restarted at 00:49:21Z with `PYTHONUNBUFFERED=1`.

## H1: Qwen4 UD-Q4_K_XL, HIP, upstream b13035

- Alias `local-qwen4-35b-a3b-q4kxl-hip`; binary `$LLAMA_HIP_SRC/build/bin/llama-server`, same commit, sha256 `e391adbc2031a1459b5c91903c322da01becaa0afcb399a0e45ccbfed554ba6c`; Release build with `GGML_HIP=ON`, `AMDGPU_TARGETS=gfx1030`, `GGML_HIP_NO_VMM=ON`, `GGML_HIP_ROCWMMA_FATTN=OFF` (same source of information; excerpt in [artifacts/cmake_cache_excerpt.txt](artifacts/cmake_cache_excerpt.txt)).
- HIP settings as above; core dumps not enabled; launch 2026-12-07T01:40:25Z.

## H2: Flash-Next UD-IQ3_XXS control, HIP, upstream b13035

- Alias `local-flash-next-iq3-hip`; same binary as H1; launch 2026-12-07T02:40:22Z. The cells ran as one detached bash loop; the aider run was not wrapped in a script that captured its exit code.

## H3: Qwen4 UD-Q5_K_XL, HIP, upstream b13035

- Alias `local-qwen4-35b-a3b-q5kxl-hip`; same binary as H1; launch 2026-12-07T04:16:31Z.
