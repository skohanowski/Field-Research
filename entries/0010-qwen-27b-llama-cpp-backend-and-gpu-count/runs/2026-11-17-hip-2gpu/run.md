---
status: unverified
---

# hip-2gpu

Run status is `unverified`: the harness status was `ok` (5 cells complete with valid rows, `artifacts/status.txt`), every measured figure was recomputed from the raw client rows by the author of this folder, and none was independently verified.

## Purpose

llama.cpp HIP on both cards, layer split 1:1, `HSA_ENABLE_SDMA=0`; no interference cell. One configuration of [entry 0010](../../README.md); cell names are those of [method/README.md](../../../../method/README.md).

## Differences from procedure

- Cells run: `single12k_cold`, `single12k_warm`, `single12k_exact_repeat`, `x4_cold`, `x4_warm`. The exact-repeat cell and the interference cell are additions to the method page; no aider or OpenCode cell was planned.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`); the method page records the earlier switch to `manual` for the 2026-11-09 matrix.
- Each benchmark call ran in the foreground under a 580 s timeout with a thermal guard and publisher snapshot before every seed (`artifacts/cells/*/guard_runs.txt`, `bench_cmds.txt`); a 16-token warm-up request preceded the cells (`artifacts/warmup.json`).
- The server listened on all interfaces (`--host 0.0.0.0`); the benchmark client addressed it on the local host.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts called by the harness.
- The harness run note (`artifacts/run_notes.md`) is published as written apart from path and host-name replacement; its statement that this build has no `draft-mtp: statistics` log line is wrong for the server log of this run (see below).
- The server logs are published whole; in the llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.

## Outcome

- **Single stream, cold (3 requests):** first token 19.20 s (19.14 to 19.22); decode 27.10 t/s (26.59 to 27.51); prompt 12064 to 12068 tokens, 0 reused; 3 requests (`results.jsonl` single12k_cold).
- **Single stream, warm (3 requests):** first token 2.79 s (2.79 to 2.80); decode 25.45 t/s (24.77 to 26.16); 11040 tokens reused, 1025 to 1027 evaluated; 3 requests (`results.jsonl` single12k_warm).
- **Exact repeat (1 request):** first token 0.18 s; decode 24.84 t/s; 12061 tokens reused, 4 evaluated; 1 request (`results.jsonl` single12k_exact_repeat).
- **Four streams, cold:** aggregate 15.26 t/s (by call 15.18, 15.33, 15.26); per-stream decode 10.24 t/s (5.86 to 15.16); first token 63.0 s (36.5 to 76.9); longest gap between chunks 7.0 s; 12 of 12 streams ended at the 400-token limit.
- **Four streams, warm:** aggregate 43.84 t/s (by call 40.00, 43.84, 44.53); per-stream decode 15.16 t/s (13.26 to 17.64); first token 8.5 s (6.8 to 9.9); longest gap between chunks 2.9 s; 11043 tokens reused; 7 of 12 streams ended at the 400-token limit.
- **MTP:** draft context created: log line 211 (`creating MTP draft context`) then line 252 (`speculative decoding context initialized`); last of 37 statistics lines (line 2003): drafted 15607, accepted 9007 tokens (0.577), mean accepted length 2.73; all 36 client rows: draft_n 15585, accepted 9000.
- **GPU memory:** peak 13.41 GiB on 01:00.0 (recorded 13730) and 16.32 GiB on 02:00.0 (recorded 16707).
- **Health:** no server exit, error response or aborted request was recorded; the kernel log since launch was empty.

## The harness note on the MTP log

`artifacts/run_notes.md` says: "this llama.cpp build has no 'draft-mtp: statistics' log line ... so drafted-token evidence is only draft_n > 0 in the result rows". The server log of this run contains 37 lines `spec common_specu: statistics draft-mtp: ...` (the last at line 2003 of `artifacts/server.log`). The note is wrong on this point; the figures in this folder use those lines and the client rows.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-17 23:50:35 | run start label=h27-2gpu cap_epoch=1794965435 |
| 2026-11-17 23:50:38 | start_llama.sh rc=0 |
| 2026-11-17 23:50:48 | wait_llama.sh rc=0 |
| 2026-11-17 23:50:50 | cell single12k_cold start |
| 2026-11-17 23:52:46 | cell single12k_cold rc=0 |
| 2026-11-17 23:52:46 | cell single12k_warm start |
| 2026-11-17 23:54:13 | cell single12k_warm rc=0 |
| 2026-11-17 23:54:13 | cell single12k_exact_repeat start |
| 2026-11-17 23:54:27 | cell single12k_exact_repeat rc=0 |
| 2026-11-17 23:54:27 | cell x4_cold start |
| 2026-11-17 23:59:43 | cell x4_cold rc=0 |
| 2026-11-17 23:59:43 | cell x4_warm start |
| 2026-11-18 00:03:15 | cell x4_warm rc=0 |
| 2026-11-18 00:03:36 | stop_llama.sh rc=0 |
| 2026-11-18 00:03:36 | run end outcome=ok (script rc=0) |

## Sources

All files are in this run folder. Figures: `results.jsonl`, `artifacts/cells/<cell>/bench.jsonl` (raw client rows), `artifacts/analyze.py` (the recomputation), `artifacts/server.log`, `artifacts/sampler.log` and `artifacts/cells/*/run_telemetry.log` (memory), `artifacts/thermal.log` and `artifacts/cells/*/thermal.log`.
