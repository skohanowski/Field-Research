---
status: unverified
---

# Single and four-stream cells, vLLM 0.31.0+rdna, TP2, no speculative decoding

Run status is `unverified`: two cells were measured and none was independently checked; five cells are `not-run`.

## Purpose

Measure the 12k-token single-stream and four-stream warm cells (cell names as in [method/README.md](../../../../method/README.md)) for Qwen3.8-27B GPTQ 4-bit served by vLLM over both GPUs with tensor parallelism 2 and speculative decoding off. The same model with MTP is the run [2026-11-08-tp2-mtp](../2026-11-08-tp2-mtp/run.md); the container launch fixes shared by both are described in [entry 0001](../../../0001-vllm-rdna-zero-gpus/README.md).

## Differences from procedure

- Prompts are sized by a characters-per-token ratio (0.27), not with the server's tokenizer; the server counted 11402 to 11412 prompt tokens per request (`artifacts/client-rows.jsonl`, field `prompt_tokens_usage`).
- `x4_warm` has one measured run, not three measured seeds. The call ran two runs of four streams; run 0 contains the cache-priming stream and run 1 is the measured run (`results.jsonl`, line 2).
- The launcher is the unmodified vLLM launcher with two environment changes (`LD_PRELOAD` of the system `libamd_smi`, `VLLM_RDNA_AR=0`), and `--kv-cache-dtype auto` (fp16) passed by the caller (`artifacts/launch-diff-as-run.txt`). `artifacts/start_vllm.sh` is a parameterised copy of the launcher file; the container's running environment was not captured.
- `single12k_warm`, `x4_cold`, the 40k interference cell, the aider subset and the OpenCode probes were not run (rows dropped from `results.jsonl`: they recorded no figure).
- The loopback address in the recorded server arguments, log excerpts and client commands is written `localhost`; the server bound the loopback interface on port 8300.
- Benchmark client, wrapper, thermal guard and watchdog scripts are not in the repository, and no per-cell command line was saved (`artifacts/bench-commands.txt`).

## Outcome

No cell failed or aborted. Not run: five cells (see above). Every measured figure is `unverified`.

- **Single stream, 12k prompt, cold (seeds 0, 1, 2):** first token 15.00, 15.06 and 15.05 s; decode 24.74, 24.75 and 24.73 t/s; 478, 426 and 484 completion tokens, all `stop` (`results.jsonl` line 1, `artifacts/bench-output.txt`).
- **Four streams, warm, measured run:** 59.2 t/s aggregate over a wall time of 24.58 s (sum of tokens over wall time), 73.6 t/s as the sum of per-stream decode rates, 18.87 t/s per-stream median; first token 3.40 s for three streams and 0.92 s for one; 10976 prompt tokens cached on each of the four streams; three of four streams ran to the 400-token limit (`results.jsonl`, line 2).
- **Four streams, warm, priming run:** aggregate 39.9 t/s, first token 17.04 s on all four streams; three streams already report 10976 cached tokens, consistent with prefix sharing within the concurrent batch. It is not a measured warm run.
- **Server:** all 11 requests finished (`stop` 5, `length` 6, no abort or error); no preemption; prefix cache queried 125480 prompt tokens and hit 76832 (61.2 percent) over the instance's life; no speculative-decoding series exists in the metrics (`artifacts/metrics-excerpt.txt`).
- **Memory:** weights 9.61 GiB per GPU; KV pool 497,922 tokens (15.83 GiB per GPU, concurrency 3.80 at 131,072 tokens); VRAM in use 27283 MB on each GPU after boot and 28721 MB after the first cell and until the end (`artifacts/boot-excerpt.txt:18,19,21,22`, `artifacts/vram-after-boot.txt`, `artifacts/thermal-snapshots.txt`).
- **Thermal:** highest hotspot 49 C and memory 58 C, at most 75 W per GPU in the snapshots taken around each cell; throttle flags were not captured (`artifacts/thermal-snapshots.txt`).
- **Kernel log:** the session report states that there were no kernel-log alerts; no kernel-log excerpt from the run window is saved (`artifacts/report-excerpts.txt`).

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 04:12:01 | Image digest resolved for the preceding container start (the MTP configuration, run 2026-11-08-tp2-mtp); 1220 s before this launch | `artifacts/image-digest.txt:4` |
| 04:32:21 | Container launched (epoch 1794112341) | `artifacts/launch-utc.txt`, `artifacts/launch-epoch.txt`, `artifacts/image-digest.txt:5` |
| 04:33:27 | Weights loaded (7.3 s) | `artifacts/boot-excerpt.txt` |
| 04:34:09 | Engine initialised (41.4 s, of which compilation 22.1 s) | `artifacts/boot-excerpt.txt` |
| 04:34:12 | API server listening | `artifacts/boot-excerpt.txt` |
| 04:34:29 | First model-list response (epoch 1794112469, 128 s after launch) | `artifacts/models.json` |
| 04:34:30 | `single12k_cold` seed 0 starts; seeds 1 and 2 at 04:35:04 and 04:35:37 | `artifacts/client-rows.jsonl` |
| 04:36:13 | `x4_warm` run 0 starts; run 1 at 04:36:51 | `artifacts/client-rows.jsonl` |
| 04:37:16 | Last cell snapshot taken; last snapshot of the instance 04:37:24 | `artifacts/thermal-snapshots.txt` |

## Sources

All files are in `artifacts/`. Figures: `results.jsonl` lines 1 and 2 from `client-rows.jsonl` (raw client rows without per-chunk logs) and `bench-output.txt` (client console output). Launch: `launch-args-as-run.json` (arguments recorded by the wrapper at the first and last cell), `launch-diff-as-run.txt`, `start_vllm.sh`. Engine: `boot-excerpt.txt`, `metrics-excerpt.txt`. Context for the environment changes: `peer-probe.txt`, `report-excerpts.txt`.
