# Procedure

What the operator's harness did on 2026-12-30 and 2026-12-31 (UTC). The harness scripts (window runners, the long-prompt client, the memory guard, the summariser) are not in this repository, so this is a description, not a runnable script. Paths, ports and model names are placeholders.

## Preconditions common to the three windows
- The Flash-Next service on these cards was stopped by the harness at the start of each window, with the operator's marker file in the window folder, and restored at its end: unit started, health read, `/v1/models`, `/props`, `/slots` and one chat request checked (`restore.log` in each run folder; `RESTORE_STATUS=OK`).
- One test server at a time; a minimum gap of 930 s between starts; before each step a guard for thermal margin, host memory and new amdgpu kernel events; a memory guard that stops the arm's server when MemAvailable stays under 6 GiB twice in a row (long-prompt run); a 1 Hz sampler of VRAM, GTT, power, temperature and host memory and a 5 s clock sampler for the whole window.
- The hix2 server was started with `env -i` and an explicit list of variables, so nothing from the caller's environment reached it.

## Servers
hix2, arms H and T of the speed run and the aider rerun (a 49,152-token limit per sequence):
```
env -i PATH=... HOME=<state>/hix-home LANG=C.UTF-8 [HIX2_QWEN4_MIXED_PREFILL_CHUNK=256] <hix2 binary> serve <FITQ model dir> \
  --offline --gpus 0,1 --p2p off --speculator none --no-vision --host localhost --port 8410 \
  --served-model-name flashnext-fitq --hsaco-dir <hsaco dir> --kv-cache int8 --max-active-seqs 4 --max-seq-len 49152
```
Arm H has no `HIX2_QWEN4_MIXED_PREFILL_CHUNK`; arm T and the aider rerun have it set to 256. The long-prompt arms use `--max-seq-len 131584` (V and K), `262144` (X), always with `HIX2_QWEN4_MIXED_PREFILL_CHUNK=256`; arms K and X add `--kv-resident 16384` (their server logs print a `kv-stream` line with the resident, host and mirror sizes). The exact lines are in each `artifacts/arm-*/cmdline.txt`.

llama.cpp Vulkan b12191 (arm L), speed run, the flags of the `vulkan-base-sidecar` run of [0011](../0011-flash-next-mtp-llama-cpp/) (its `procedure.md`) plus `--spec-type none`, on another host and port:
```
llama-server -m <UD-IQ3_XXS first shard> --alias <alias> -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 \
  --lazy-mode on --load-mode none --spec-type none --host localhost --port 8401 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 \
  -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja \
  --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```
Long-prompt run, arm L: `-c 262144 --kv-unified -b 2048 -ub 512`, the same `-np 4`, q8_0 KV, `-fa on`, `--no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift`, reasoning off, `--reasoning-format deepseek`, temperature 0, port 8401 and `-lv 4` (`artifacts/arm-L/cmdline.txt`).

## Speed run (12K and 40K prompts)
The client `bench_conc.py` (not in this repository, sha256 `e9570eeb...`) once per seed, foreground, with `--no-think` and `--extra-json '{"enable_thinking": false}'`, 580 s per call for arm L, 1,500 s for H and T. Cells: `single12k_cold` seeds 0 to 2, `single12k_warm` seeds 0 to 3 (seed 0 primes), `x4_cold` seeds 0 to 2, `x4_warm` seeds 0 to 3, `interference_2x40k_cold` seeds 0 and 1. Per arm: launch, health, a 16-token warm-up request, two answer probes, the five cells, stop. Per-request rows: `artifacts/arm-*/std/<cell>/bench.jsonl`; the exact call per cell: `bench_cmds.txt` beside it.

## Aider rerun
The 60 exercises of [method/aider-subset60.txt](../../method/aider-subset60.txt), the stage and container of entry [0028](../0028-flash-next-fitq-hix2-aider-v620/): aider 0.86.3.dev commit 5dc9490, whole-file format, no repository map, no streaming, 2 tries, 4 threads, 600 s request timeout (aider's default), thinking on, temperature 1.0, top_p 0.95, top_k 20 in the request body, container memory limit 12 GiB, the wire-capture wrapper recording parameters and answer sizes without message text. The server was the speed run's arm T line. The command and settings are `runs/2026-12-30-aider3-chunk256-hix2/artifacts/aider/command.txt` and `model-settings.yml`.

## Long-prompt run
Four servers one after another (L, V, K, X), each with the same client (`long_client.py`, not in this repository): one POST per stream, streaming with usage, `max_tokens` 400 (100 for the short prompts), `enable_thinking` false, temperature 0; four-stream cells send all four requests within 3 to 6 ms of each other. Before and after each cell a snapshot of host memory, per-card VRAM and GTT, the server process, and the hix2 `/metrics` counters (preempted, cancelled, HTTP errors, radix evicted, saved prefill tokens) or the llama.cpp `/metrics` and `/slots`; during a cell a poll of the counters every 10 s (`poll.jsonl`); the server log slice of the cell is searched for preemption, radix and ring warnings, out-of-memory and `error` lines (`log_slice.json`). The short-prompt cell: a 2K prompt alone on an idle server (baseline), then a 98K prompt, and 10 s later a different 2K prompt; valid only if the long prompt's first token comes at least 5 s after the short one was sent. A stream counts as answered only if it ends with `finish_reason` `length` at exactly its `max_tokens`.

## Derived figures
```
python3 -I artifacts/recompute_speed.py <entry folder>        > artifacts/recompute-speed-output.txt
python3 -I artifacts/recompute_long.py  <entry folder>        > artifacts/recompute-long-output.txt
python3 -I artifacts/recompute_aider.py <repo>/entries        > artifacts/recompute-aider-output.txt
```
The first two read only this entry's published rows (and the sampler and polls); the third also reads entries 0024 and 0028. The results.jsonl lines of each run were written from the same published rows by the same arithmetic (medians as in method/README.md); the scripts print the figures the README quotes that are not copied from a harness file.
