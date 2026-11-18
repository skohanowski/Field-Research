---
status: unverified
---

# Cold 12k-token prompt, single stream, UD-Q3_K_XL with 8 CPU MoE layers

Run status is `unverified`: one cell was measured and none was independently checked; five protocol cells were not run.

## Purpose

Measure the first load of the UD-Q3_K_XL quantisation of Qwen3.8-Flash-Next on the HIP build of llama.cpp on two V620 GPUs: whether it loads with full offload plus `--n-cpu-moe 8`, and how fast one stream prefills and decodes a cold 12k-token prompt.

## Differences from procedure

- One slot of 32768 tokens (`-np 1 -c 32768`) instead of the protocol's 4 slots of 49152 tokens (`artifacts/props.json`: `total_slots` 1, `n_ctx` 32768; protocol comparability rule 1).
- Only `single12k_cold` was run. `single12k_warm`, `x4_cold`, `x4_warm`, `aider_polyglot_subset60` and `opencode_probes` were not run; their placeholder rows were dropped from `results.jsonl`. The rows in `artifacts/client-rows.jsonl` are all cold.
- The three seeds ran as three separate client calls (a three-run call risked the client tool's 600 s limit), so the instruction line of the prompt is identical across the three runs; each prompt differs by seed (three different `prompt_sha256` values in `artifacts/client-rows.jsonl`). `max_tokens` 600; every run ended on a natural stop at 457 to 513 tokens (`finish_reason` stop), so it is not a pure 600-token cell.
- Server-side placement and `/props` were captured at default log verbosity (no `-lv 4`), so `artifacts/server.log` has no tensor-placement lines.
- The protocol's 900 s start-to-start rule and the per-seed guard are not evidenced for this run: only the guard output after the server stopped is kept (`artifacts/guard_final.txt`: available memory 43 GiB, margin 64.0 C).
- The benchmark client (`bench_conc.py`) and the thermal publisher are not in this repository; their exact flags for the cold calls were not saved. The calls are `--conc 1`, cold mode, reasoning off, temperature 0, 600 maximum tokens, seeds 0, 1 and 2, as stated in the operator's report and consistent with the rows (`artifacts/bench-seed*.out:1`, `artifacts/client-rows.jsonl`).

## Outcome

Failures and gaps first.

- **Six cells in the protocol, five not run** (their placeholder rows were dropped from `results.jsonl`).
- **The first start did not become healthy.** The same command without `--n-cpu-moe 8`, launched 21:51:04, answered `/health` with 503 until it was stopped at about 22:21; its log ends at the line `failed to fit params to free device memory: n_gpu_layers already set by user to 99, abort` (`artifacts/start1-server.log:5`, `artifacts/start1-state-at-stall.txt`, `artifacts/dmesg-excerpts.txt`). That behaviour belongs to a different configuration and is the subject of entry [0003](../../../0003-flash-next-mmap-load-stall/README.md). It is listed because the measured start is the second attempt.
- **Kernel messages during the measured start.** The kernel-log dump taken after the benchmark holds 3276 lines `amdgpu: SVM mapping failed, exceeds resident system memory limit`, timestamped 22:27:04 to 22:33:25, inside the measured start's load window (22:22:00 to about 22:33:30). The dump is capped at the same line count as the dump of the failed first start, so the true number and the onset are unknown (`artifacts/dmesg-excerpts.txt`). The server loaded and served all requests despite these messages. The operator's report states that no such messages appeared during this start; the dump contradicts that statement, and the dump is used here.
- **Memory at load completion.** Used VRAM after load 22617 MB on GPU 0 and 28812 MB on GPU 1; free 8087 MB and 1892 MB (`artifacts/mem_after_load.txt`).

Measured (`unverified`), cell `single12k_cold`, prompt of 12064 to 12068 tokens, 457 to 513 generated tokens:

| Seed | Prompt tokens | Time to first token (s) | Prefill (t/s) | Decode (t/s) | Generated tokens |
|---|---|---|---|---|---|
| 0 (first request after load) | 12068 | 32.751 | 368.8 | 15.869 | 476 |
| 1 | 12066 | 17.922 | 674.3 | 15.526 | 513 |
| 2 | 12064 | 17.916 | 674.5 | 15.991 | 457 |
| median | 12066 | 17.922 | 674.3 | 15.869 | 476 |

Source: `artifacts/client-rows.jsonl` (`ttft_s`, `decode_tps`, `usage`; prefill is the server's `timings.prompt_per_second`); server-side lines in `artifacts/server.log:34-35,55-56,75-76` (prefill 368.80, 674.31 and 674.55 t/s; decode 15.84, 15.50 and 15.96 t/s) agree. `decode_tps` is generated tokens over the time from first to last streamed token; the server's own rates (15.84, 15.50 and 15.96 t/s) differ in the third digit.

Seed 0 read about 6.6 GB from the disk during the call (operator console output of the sampler; its first run wrote to the console, and that output was not kept). The sampler file of seeds 1 and 2 shows 76104 sectors (about 39 MB) read between its first and last sample, which cover 22:35:48 to 22:37:25 (`artifacts/sampler.log`). The 6.6 GB figure is therefore not traceable to a file here and is not used as a result.

Warm-up request before the benchmark (not a protocol cell): 21 prompt tokens, 10 generated tokens, 5.28 s wall, 6.07 t/s decode (`artifacts/warmup.json`: `predicted_per_second` 6.065; `artifacts/server.log:14-15`: `eval time = 1483.87 ms / 10 tokens`), with a cold page cache for the expert and embedding pages. The operator's report gives 6.7 t/s; the JSON and the server log give 6.07.

Telemetry during seeds 1 and 2 (20 samples every 5 s, `artifacts/sampler.log`): peak GPU power 250 W, peak used VRAM 28984 MB (GPU 1), highest junction temperature 59.0 C, highest memory temperature 40.0 C, lowest available host memory 42.27 GiB, highest process resident set 13.60 GiB; the publisher reported `ok` in all 20 samples. After the three runs the process resident set was 13.60 GiB, of which 12.42 GiB file-backed (`artifacts/mem_final.txt`); after load it was 4.40 GiB, of which 3.67 GiB file-backed (`artifacts/mem_after_load.txt`).

## Timeline (UTC, 2026-11-07)

| Time | Event | Source |
|---|---|---|
| 21:45:22 | Pre-launch listing of model files, build commit and memory | `artifacts/model-files.txt` |
| 21:51:04 | First start launched (no `--n-cpu-moe`); stalled | `artifacts/start-times.txt:1`, `artifacts/start1-server.log` |
| 22:22:00 | Measured start launched | `artifacts/start-times.txt:2`; the log clock of `artifacts/server.log` starts at process start, within a few seconds of this marker |
| about 22:33:30 | Server reports ready (11 min 27 s on the log clock, `artifacts/server.log:9`) | derived |
| 22:33:39 | Memory after load | `artifacts/mem_after_load.txt` |
| 22:34:15 | Warm-up request | `artifacts/warmup.json` (`created` 1794090855) |
| 22:34:25 | Seed 0 starts | `artifacts/client-rows.jsonl` (`start` 1794090865.11) |
| 22:35:48 | Seed 1 starts | `start` 1794090948.67 |
| 22:36:39 | Seed 2 starts | `start` 1794090999.83 |
| 22:37:26 | Seed 2 ends | `end` 1794091046.32 |
| 22:37:36 | Final memory reading | `artifacts/mem_final.txt` |
| about 22:37:47 | Server shuts down (log line `cleaning up before exit`, 15 min 44 s on the log clock) | derived, `artifacts/server.log:81` |
| 22:37:57 | Guard after stop: available memory 43 GiB, margin 64.0 C | `artifacts/guard_final.txt` |

## Other starts of the same quantisation

Two starts of UD-Q3_K_XL on 2026-11-09 failed with out of memory while reserving the compute buffers. They used another build, `--load-mode none` and four slots of 49152 tokens, so they are a different configuration and not part of this run. They are summarised in the entry README (Note); their evidence is `artifacts/other-setup-oom.txt`.

## Sources

All files are in `artifacts/`. Figures: `results.jsonl:1`; `client-rows.jsonl`; `server.log`; `warmup.json`; `props.json`; `mem_after_load.txt`; `mem_final.txt`; `sampler.log`; `guard_final.txt`; `dmesg-excerpts.txt`; `model-files.txt`; `cmdline.txt`.
