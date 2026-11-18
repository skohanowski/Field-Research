---
status: unverified
---

# vulkan-1gpu

Run status is `unverified`: the harness status was `ok` (6 cells complete with valid rows, `artifacts/status.txt`), every measured figure was recomputed from the raw client rows by the author of this folder, and none was independently verified.

## Purpose

llama.cpp Vulkan, Qwen3.8-27B UD-Q4_K_XL, MTP with 3 drafts, one GPU (card 02:00.0). First of the five runs of the night. One configuration of [entry 0010](../../README.md); cell names are those of [method/README.md](../../../../method/README.md).

## Differences from procedure

- Cells run: `single12k_cold`, `single12k_warm`, `single12k_exact_repeat`, `x4_cold`, `x4_warm`, `interference_2x40k`. The exact-repeat cell and the interference cell are additions to the method page; no aider or OpenCode cell was planned.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`); the method page records the earlier switch to `manual` for the 2026-11-09 matrix.
- Each benchmark call ran in the foreground under a 580 s timeout with a thermal guard and publisher snapshot before every seed (`artifacts/cells/*/guard_runs.txt`, `bench_cmds.txt`); a 16-token warm-up request preceded the cells (`artifacts/warmup.json`).
- The server listened on all interfaces (`--host 0.0.0.0`); the benchmark client addressed it on the local host.
- The model load took 32.2 s (`artifacts/healthy.time`) against 12.1 s for the later llama.cpp launches; the cause was not examined.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts called by the harness.
- The harness run note (`artifacts/run_notes.md`) is published as written apart from path and host-name replacement; its statement that this build has no `draft-mtp: statistics` log line is wrong for the server log of this run (see below).
- The server logs are published whole; in the llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.

## Outcome

- **Single stream, cold (3 requests):** first token 42.43 s (42.27 to 42.50); decode 31.21 t/s (31.16 to 31.86); prompt 12064 to 12068 tokens, 0 reused; 3 requests (`results.jsonl` single12k_cold).
- **Single stream, warm (3 requests):** first token 4.11 s (4.07 to 4.11); decode 30.25 t/s (30.04 to 30.33); 11040 tokens reused, 1025 to 1027 evaluated; 3 requests (`results.jsonl` single12k_warm).
- **Exact repeat (1 request):** first token 0.21 s; decode 30.23 t/s; 12061 tokens reused, 4 evaluated; 1 request (`results.jsonl` single12k_exact_repeat).
- **Four streams, cold:** aggregate 7.50 t/s (by call 7.50, 7.58, 7.49); per-stream decode 6.26 t/s (2.90 to 11.98); first token 145.5 s (71.8 to 173.5); longest gap between chunks 15.4 s; 12 of 12 streams ended at the 400-token limit.
- **Four streams, warm:** aggregate 28.11 t/s (by call 28.59, 27.69, 28.11); per-stream decode 11.06 t/s (10.05 to 12.65); first token 17.3 s (16.9 to 17.6); longest gap between chunks 0.5 s; 11042 tokens reused; 4 of 12 streams ended at the 400-token limit.
- **40k prompt beside a decoding stream:** 2 pairs (seeds 0, 1): the running stream decoded 0.23 and 0.19 t/s while the second 40k prompt prefilled (172.7 and 172.7 s), 2.50 and 2.37 t/s from its first token to the end of its stream (its own prefill excluded); its longest gap between chunks 20.4 and 20.4 s; the second stream then decoded 11.21 and 11.29 t/s.
- **MTP:** draft context created: log line 203 (`creating MTP draft context`) then line 243 (`speculative decoding context initialized`); last of 41 statistics lines (line 2340): drafted 18003, accepted 10389 tokens (0.577), mean accepted length 2.73; all 40 client rows: draft_n 17981, accepted 10382.
- **GPU memory:** peak 26.26 GiB on the used card 02:00.0 (recorded 26890), the other card read 16 (0.02 GiB) throughout.
- **Health:** no server exit, error response or aborted request was recorded; the kernel log since launch was empty.

## The harness note on the MTP log

`artifacts/run_notes.md` says: "this llama.cpp build has no 'draft-mtp: statistics' log line ... so drafted-token evidence is only draft_n > 0 in the result rows". The server log of this run contains 41 lines `spec common_specu: statistics draft-mtp: ...` (the last at line 2340 of `artifacts/server.log`). The note is wrong on this point; the figures in this folder use those lines and the client rows.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-17 22:00:05 | run start label=v27-1gpu cap_epoch=1794959405 |
| 2026-11-17 22:00:08 | start_llama.sh rc=0 |
| 2026-11-17 22:00:38 | wait_llama.sh rc=0 |
| 2026-11-17 22:00:40 | cell single12k_cold start |
| 2026-11-17 22:03:35 | cell single12k_cold rc=0 |
| 2026-11-17 22:03:35 | cell single12k_warm start |
| 2026-11-17 22:05:32 | cell single12k_warm rc=0 |
| 2026-11-17 22:05:32 | cell single12k_exact_repeat start |
| 2026-11-17 22:05:49 | cell single12k_exact_repeat rc=0 |
| 2026-11-17 22:05:49 | cell x4_cold start |
| 2026-11-17 22:16:29 | cell x4_cold rc=0 |
| 2026-11-17 22:16:29 | cell x4_warm start |
| 2026-11-17 22:22:38 | cell x4_warm rc=0 |
| 2026-11-17 22:22:38 | cell interference_2x40k start |
| 2026-11-17 22:35:26 | cell interference_2x40k rc=0 |
| 2026-11-17 22:35:48 | stop_llama.sh rc=0 |
| 2026-11-17 22:35:48 | run end outcome=ok (script rc=0) |

## Sources

All files are in this run folder. Figures: `results.jsonl`, `artifacts/cells/<cell>/bench.jsonl` (raw client rows), `artifacts/analyze.py` (the recomputation), `artifacts/server.log`, `artifacts/sampler.log` and `artifacts/cells/*/run_telemetry.log` (memory), `artifacts/thermal.log` and `artifacts/cells/*/thermal.log`.
