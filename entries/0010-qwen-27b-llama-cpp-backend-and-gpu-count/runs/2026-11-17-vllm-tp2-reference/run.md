---
status: unverified
---

# vllm-tp2-reference

Run status is `unverified`: the harness status was `ok` (5 cells complete with valid rows, `artifacts/status.txt`), every measured figure was recomputed from the raw client rows by the author of this folder, and none was independently verified.

## Purpose

Reference only: vLLM 0.31.0+rdna with GPTQ 4-bit, tensor parallel 2 and MTP with 2 speculative tokens, same four-slot geometry and client. Not a controlled comparison with the llama.cpp rows; no interference cell. One configuration of [entry 0010](../../README.md); cell names are those of [method/README.md](../../../../method/README.md).

## Differences from procedure

- Cells run: `single12k_cold`, `single12k_warm`, `single12k_exact_repeat`, `x4_cold`, `x4_warm`. The exact-repeat cell and the interference cell are additions to the method page; no aider or OpenCode cell was planned.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`); the method page records the earlier switch to `manual` for the 2026-11-09 matrix.
- Each benchmark call ran in the foreground under a 580 s timeout with a thermal guard and publisher snapshot before every seed (`artifacts/cells/*/guard_runs.txt`, `bench_cmds.txt`); a 16-token warm-up request preceded the cells (`artifacts/warmup.json`).
- The prompts were sized by characters (`--tokens-per-char 0.27`), not with a tokenizer endpoint, so the prompt token counts differ from the llama.cpp runs (11401 to 11412 against 12064 to 12074).

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts called by the harness.
- The harness run note (`artifacts/run_notes.md`) is published as written apart from path and host-name replacement.
- The numeric IPv4 loopback address was replaced by `localhost` in the docker command, device resolution, docker boot log, server log, client command files and harness scripts (the raw `--host` argument was the numeric loopback address); `localhost` is not the bind argument as run.
- The server logs are otherwise published whole; in the llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.

## Outcome

- **Single stream, cold (3 requests):** first token 15.26 s (15.22 to 15.26); decode 43.91 t/s (43.90 to 45.64); prompt 11402 to 11406 tokens, 0 reused; 3 requests (`results.jsonl` single12k_cold).
- **Single stream, warm (3 requests):** first token 1.71 s (1.70 to 1.71); decode 45.22 t/s (44.97 to 46.25); prompt 11403 to 11405 tokens, 10400 served from the cache; 3 requests (`results.jsonl` single12k_warm).
- **Exact repeat (1 request):** first token 1.70 s; decode 45.25 t/s; prompt 11403 tokens, 10400 served from the cache; 1 request (`results.jsonl` single12k_exact_repeat).
- **Four streams, cold:** aggregate 20.61 t/s (by call 20.61, 20.48, 20.68); per-stream decode 14.19 t/s (7.29 to 24.42); first token 48.3 s (22.6 to 60.7); longest gap between chunks 10.6 s; 11 of 12 streams ended at the 400-token limit.
- **Four streams, warm:** aggregate 68.75 t/s (by call 68.18, 68.75, 68.98); per-stream decode 24.09 t/s (19.36 to 27.05); first token 6.5 s (1.8 to 6.5); longest gap between chunks 4.6 s; 10400 tokens served from the cache; 9 of 12 streams ended at the 400-token limit.
- **MTP:** MTP with 2 speculative tokens (log line 31); sum of the 38 SpecDecoding log lines: drafted 11524, accepted 8030 tokens (0.697); includes warm-up and primer requests.
- **GPU memory:** peak 28.70 GiB on 01:00.0 (recorded 29386) and 28.70 GiB on 02:00.0 (recorded 29386).
- **Health:** no server exit, error response or aborted request was recorded; the kernel log since launch was empty.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-17 23:35:34 | run start label=vllm-27b-tp2 cap_epoch=1794963934 |
| 2026-11-17 23:35:38 | run_vllm.sh rc=0 |
| 2026-11-17 23:37:35 | poll_vllm.sh rc=0 |
| 2026-11-17 23:37:36 | cell single12k_cold start |
| 2026-11-17 23:38:51 | cell single12k_cold rc=0 |
| 2026-11-17 23:38:51 | cell single12k_warm start |
| 2026-11-17 23:39:48 | cell single12k_warm rc=0 |
| 2026-11-17 23:39:48 | cell single12k_exact_repeat start |
| 2026-11-17 23:39:59 | cell single12k_exact_repeat rc=0 |
| 2026-11-17 23:39:59 | cell x4_cold start |
| 2026-11-17 23:43:53 | cell x4_cold rc=0 |
| 2026-11-17 23:43:53 | cell x4_warm start |
| 2026-11-17 23:45:26 | cell x4_warm rc=0 |
| 2026-11-17 23:45:51 | stop_vllm.sh rc=0 |
| 2026-11-17 23:45:51 | run end outcome=ok (script rc=0) |

## Sources

All files are in this run folder. Figures: `results.jsonl`, `artifacts/cells/<cell>/bench.jsonl` (raw client rows), `artifacts/analyze.py` (the recomputation), `artifacts/server.log`, `artifacts/sampler.log` and `artifacts/cells/*/run_telemetry.log` (memory), `artifacts/thermal.log` and `artifacts/cells/*/thermal.log`.
