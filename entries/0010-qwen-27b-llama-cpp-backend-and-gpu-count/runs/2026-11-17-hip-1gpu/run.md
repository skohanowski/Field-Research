---
status: unverified
---

# hip-1gpu

Run status is `unverified`: the harness status was `ok` (6 cells complete with valid rows, `artifacts/status.txt`), every measured figure was recomputed from the raw client rows by the author of this folder, and none was independently verified.

## Purpose

llama.cpp HIP, same model and flags as vulkan-1gpu, one GPU (card 02:00.0), `HSA_ENABLE_SDMA` not set. One configuration of [entry 0010](../../README.md); cell names are those of [method/README.md](../../../../method/README.md).

## Differences from procedure

- Cells run: `single12k_cold`, `single12k_warm`, `single12k_exact_repeat`, `x4_cold`, `x4_warm`, `interference_2x40k`. The exact-repeat cell and the interference cell are additions to the method page; no aider or OpenCode cell was planned.
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`); the method page records the earlier switch to `manual` for the 2026-11-09 matrix.
- Each benchmark call ran in the foreground under a 580 s timeout with a thermal guard and publisher snapshot before every seed (`artifacts/cells/*/guard_runs.txt`, `bench_cmds.txt`); a 16-token warm-up request preceded the cells (`artifacts/warmup.json`).
- The server listened on all interfaces (`--host 0.0.0.0`); the benchmark client addressed it on the local host.
- `HSA_ENABLE_SDMA` was not set by the launcher; the two-GPU HIP run set it to 0.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts called by the harness.
- The harness run note (`artifacts/run_notes.md`) is published as written apart from path and host-name replacement; its statement that this build has no `draft-mtp: statistics` log line is wrong for the server log of this run (see below).
- The server logs are published whole; in the llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.

## Outcome

- **Single stream, cold (3 requests):** first token 28.68 s (28.54 to 28.69); decode 34.65 t/s (33.94 to 35.16); prompt 12064 to 12068 tokens, 0 reused; 3 requests (`results.jsonl` single12k_cold).
- **Single stream, warm (3 requests):** first token 2.81 s (2.80 to 2.83); decode 32.45 t/s (31.56 to 33.36); 11040 tokens reused, 1025 to 1027 evaluated; 3 requests (`results.jsonl` single12k_warm).
- **Exact repeat (1 request):** first token 0.17 s; decode 31.54 t/s; 12061 tokens reused, 4 evaluated; 1 request (`results.jsonl` single12k_exact_repeat).
- **Four streams, cold:** aggregate 11.47 t/s (by call 11.47, 11.48, 11.42); per-stream decode 9.68 t/s (4.37 to 19.28); first token 93.0 s (48.3 to 116.8); longest gap between chunks 10.2 s; 12 of 12 streams ended at the 400-token limit.
- **Four streams, warm:** aggregate 44.13 t/s (by call 43.97, 44.13, 45.40); per-stream decode 17.75 t/s (16.04 to 20.26); first token 11.4 s (8.3 to 11.8); longest gap between chunks 3.1 s; 11042 tokens reused; 7 of 12 streams ended at the 400-token limit.
- **40k prompt beside a decoding stream:** 2 pairs (seeds 0, 1): the running stream decoded 0.34 and 0.34 t/s while the second 40k prompt prefilled (113.4 and 113.4 s), 3.81 and 3.74 t/s from its first token to the end of its stream (its own prefill excluded); its longest gap between chunks 13.2 and 13.2 s; the second stream then decoded 13.75 and 17.79 t/s.
- **MTP:** draft context created: log line 203 (`creating MTP draft context`) then line 243 (`speculative decoding context initialized`); last of 41 statistics lines (line 2231): drafted 17725, accepted 10400 tokens (0.587), mean accepted length 2.76; all 40 client rows: draft_n 17703, accepted 10393.
- **GPU memory:** peak 26.93 GiB on the used card 02:00.0 (recorded 27579), the other card read 16 (0.02 GiB) throughout.
- **Health:** no server exit, error response or aborted request was recorded; the kernel log since launch was empty.

## The harness note on the MTP log

`artifacts/run_notes.md` says: "this llama.cpp build has no 'draft-mtp: statistics' log line ... so drafted-token evidence is only draft_n > 0 in the result rows". The server log of this run contains 41 lines `spec common_specu: statistics draft-mtp: ...` (the last at line 2231 of `artifacts/server.log`). The note is wrong on this point; the figures in this folder use those lines and the client rows.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-17 23:11:26 | run start label=h27-1gpu cap_epoch=1794962486 |
| 2026-11-17 23:11:29 | start_llama.sh rc=0 |
| 2026-11-17 23:11:39 | wait_llama.sh rc=0 |
| 2026-11-17 23:11:40 | cell single12k_cold start |
| 2026-11-17 23:13:52 | cell single12k_cold rc=0 |
| 2026-11-17 23:13:52 | cell single12k_warm start |
| 2026-11-17 23:15:17 | cell single12k_warm rc=0 |
| 2026-11-17 23:15:17 | cell single12k_exact_repeat start |
| 2026-11-17 23:15:28 | cell single12k_exact_repeat rc=0 |
| 2026-11-17 23:15:28 | cell x4_cold start |
| 2026-11-17 23:22:29 | cell x4_cold rc=0 |
| 2026-11-17 23:22:29 | cell x4_warm start |
| 2026-11-17 23:26:35 | cell x4_warm rc=0 |
| 2026-11-17 23:26:35 | cell interference_2x40k start |
| 2026-11-17 23:35:12 | cell interference_2x40k rc=0 |
| 2026-11-17 23:35:34 | stop_llama.sh rc=0 |
| 2026-11-17 23:35:34 | run end outcome=ok (script rc=0) |

## Sources

All files are in this run folder. Figures: `results.jsonl`, `artifacts/cells/<cell>/bench.jsonl` (raw client rows), `artifacts/analyze.py` (the recomputation), `artifacts/server.log`, `artifacts/sampler.log` and `artifacts/cells/*/run_telemetry.log` (memory), `artifacts/thermal.log` and `artifacts/cells/*/thermal.log`.
