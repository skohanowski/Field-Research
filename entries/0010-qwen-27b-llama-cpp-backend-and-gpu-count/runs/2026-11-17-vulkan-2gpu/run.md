---
status: unverified
---

# vulkan-2gpu

Run status is `unverified`: the harness status was `ok` (6 cells complete with valid rows, `artifacts/status.txt`), every measured figure was recomputed from the raw client rows by the author of this folder, and none was independently verified.

## Purpose

The same server on both cards with a layer split 1:1. One configuration of [entry 0010](../../README.md); cell names are those of [method/README.md](../../../../method/README.md).

## Differences from procedure

- Cells run: `single12k_cold`, `single12k_warm`, `single12k_exact_repeat`, `x4_cold`, `x4_warm`, `interference_2x40k`. The exact-repeat cell and the interference cell are additions to the method page; no aider or OpenCode cell was planned.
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

- **Single stream, cold (3 requests):** first token 41.76 s (41.72 to 42.28); decode 26.49 t/s (26.33 to 26.95); prompt 12064 to 12068 tokens, 0 reused; 3 requests (`results.jsonl` single12k_cold).
- **Single stream, warm (3 requests):** first token 4.10 s (4.06 to 4.10); decode 25.54 t/s (25.42 to 25.61); 11040 tokens reused, 1025 to 1027 evaluated; 3 requests (`results.jsonl` single12k_warm).
- **Exact repeat (1 request):** first token 0.22 s; decode 25.47 t/s; 12061 tokens reused, 4 evaluated; 1 request (`results.jsonl` single12k_exact_repeat).
- **Four streams, cold:** aggregate 7.61 t/s (by call 7.55, 7.65, 7.61); per-stream decode 5.90 t/s (2.91 to 11.94); first token 136.3 s (70.5 to 171.5); longest gap between chunks 14.8 s; 12 of 12 streams ended at the 400-token limit.
- **Four streams, warm:** aggregate 27.53 t/s (by call 27.53, 27.58, 27.35); per-stream decode 10.14 t/s (9.36 to 12.13); first token 16.5 s (12.1 to 17.1); longest gap between chunks 4.4 s; 11043 tokens reused; 6 of 12 streams ended at the 400-token limit.
- **40k prompt beside a decoding stream:** 2 pairs (seeds 0, 1): the running stream decoded 0.24 and 0.19 t/s while the second 40k prompt prefilled (169.8 and 169.8 s), 2.49 and 2.43 t/s from its first token to the end of its stream (its own prefill excluded); its longest gap between chunks 20.1 and 20.1 s; the second stream then decoded 10.55 and 10.55 t/s.
- **MTP:** draft context created: log line 211 (`creating MTP draft context`) then line 252 (`speculative decoding context initialized`); last of 41 statistics lines (line 2365): drafted 18050, accepted 10540 tokens (0.584), mean accepted length 2.75; all 40 client rows: draft_n 18028, accepted 10533.
- **GPU memory:** peak 12.61 GiB on 01:00.0 (recorded 12913) and 15.64 GiB on 02:00.0 (recorded 16015).
- **Health:** no server exit, error response or aborted request was recorded; the kernel log since launch held two `amdgpu_gfx_profile_idle_work_handler` workqueue warnings (`artifacts/dmesg_other_since_launch.txt`).

## The harness note on the MTP log

`artifacts/run_notes.md` says: "this llama.cpp build has no 'draft-mtp: statistics' log line ... so drafted-token evidence is only draft_n > 0 in the result rows". The server log of this run contains 41 lines `spec common_specu: statistics draft-mtp: ...` (the last at line 2365 of `artifacts/server.log`). The note is wrong on this point; the figures in this folder use those lines and the client rows.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-17 22:35:48 | run start label=v27-2gpu cap_epoch=1794960948 |
| 2026-11-17 22:35:51 | start_llama.sh rc=0 |
| 2026-11-17 22:36:01 | wait_llama.sh rc=0 |
| 2026-11-17 22:36:02 | cell single12k_cold start |
| 2026-11-17 22:39:05 | cell single12k_cold rc=0 |
| 2026-11-17 22:39:05 | cell single12k_warm start |
| 2026-11-17 22:41:12 | cell single12k_warm rc=0 |
| 2026-11-17 22:41:12 | cell single12k_exact_repeat start |
| 2026-11-17 22:41:31 | cell single12k_exact_repeat rc=0 |
| 2026-11-17 22:41:31 | cell x4_cold start |
| 2026-11-17 22:52:04 | cell x4_cold rc=0 |
| 2026-11-17 22:52:04 | cell x4_warm start |
| 2026-11-17 22:58:22 | cell x4_warm rc=0 |
| 2026-11-17 22:58:22 | cell interference_2x40k start |
| 2026-11-17 23:11:05 | cell interference_2x40k rc=0 |
| 2026-11-17 23:11:26 | stop_llama.sh rc=0 |
| 2026-11-17 23:11:26 | run end outcome=ok (script rc=0) |

## Sources

All files are in this run folder. Figures: `results.jsonl`, `artifacts/cells/<cell>/bench.jsonl` (raw client rows), `artifacts/analyze.py` (the recomputation), `artifacts/server.log`, `artifacts/sampler.log` and `artifacts/cells/*/run_telemetry.log` (memory), `artifacts/thermal.log` and `artifacts/cells/*/thermal.log`.
