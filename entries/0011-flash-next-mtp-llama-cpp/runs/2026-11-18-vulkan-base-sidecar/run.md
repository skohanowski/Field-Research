---
status: unverified
---

# vulkan-base-sidecar

Run status is `unverified`: the harness status was `ok` (all 5 planned cells complete, `artifacts/status.txt`), every figure was recomputed from the raw client rows by the author of this folder, and none was independently verified. This is the same-day base for the MTP-head run [vulkan-mtp-sidecar](../2026-11-18-vulkan-mtp-sidecar/run.md): same binary, model, cards and cell list, no speculative flags.

## Purpose

Give the head run a control: llama.cpp (Vulkan (RADV), `-dev Vulkan0,Vulkan1`) serving Qwen3.8-Flash-Next UD-IQ3_XXS on both cards, without speculative decoding. Started 2026-11-18 12:29 UTC, 12 h 24 min after the two no-head launches of the first test of this entry.

## Differences from procedure

- The command line has no `--spec-type` flag at all (the earlier base of entry 0008 passed `--spec-type none`); the default is none (the plan states this, item 7 of `artifacts/sidecar-test/report/PLAN.md` under the entry), so the command line is not byte-identical to that of entry 0008. Against the head run, the only differences are the three speculative flags and `-md` (`artifacts/cmdline.txt` of each run).
- Cells run: `single12k_cold`, `single12k_warm`, `x4_cold`, `x4_warm`, `interference_2x40k`; no exact-repeat cell was planned. A 16-token warm-up request preceded them (`artifacts/warmup.json`).
- The GPU performance level was left as found, `auto` on both cards (`artifacts/env_capture.txt`).
- The server listened on all interfaces (`--host 0.0.0.0`); the client addressed it on the local host.

## What is missing

- The model file was not re-hashed; no amdgpu, Mesa or hypervisor version was captured at run time (`environment.md`).
- Not published: the benchmark client and the prompt corpus (each row carries `prompt_sha256`), the thermal publisher; empty files (`classify.err`, `stopping`, `svm_ts.txt`, `warmup.done`, `watch.out`) are not copied.
- The harness run note (`artifacts/run_notes.md`) is published as written apart from path and host-name replacement. In the server log the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address. `artifacts/analyze.py` is the recomputation script of entry 0010, unchanged.
- The kernel messages recorded since launch: one `amdgpu_gfx_profile_idle_work_handler` workqueue warning (`artifacts/dmesg_other_since_launch.txt`), the same line the 0010 runs record.

## Outcome

- **Server start:** healthy 62.4 s after launch; model on both cards (`artifacts/device_resolution.txt`); no speculative lines in the log.
- **Single stream, cold (3 requests):** first token 14.855 s (14.675 to 16.742); decode 31.90 t/s (31.74 to 32.55); 0 tokens reused (`results.jsonl` single12k_cold).
- **Single stream, warm (3 requests):** first token 2.196 s (2.177 to 2.220); decode 31.47 t/s (31.41 to 31.48); 11040 tokens reused (`results.jsonl` single12k_warm).
- **Four streams, cold (3 calls):** aggregate 16.94 t/s (by call 16.94, 17.82, 16.57); per-stream decode 11.62 t/s (5.99 to 18.19); first token 52.39 s (24.48 to 66.12); longest gap between chunks 6.15 s; 9 of 12 streams ended at the 400-token limit.
- **Four streams, warm (3 calls):** aggregate 50.58 t/s (by call 50.36, 50.58, 50.83); per-stream decode 17.50 t/s (15.87 to 17.66); first token 8.75 s (6.32 to 9.01); 12 of 12 streams ended at the limit.
- **40k prompt beside a decoding stream:** 2 pairs (seeds 0, 1): the running stream decoded 0.225 and 0.216 t/s while the second 40k prompt prefilled (66.7 and 69.6 s); its decode from first token to end 4.60 and 5.95 t/s; second stream decode 14.11 and 23.95 t/s (`results.jsonl` interference_2x40k).
- **Memory (highest of 34 readings, 30 s apart):** VRAM 28.23 GiB on 01:00.0 and 28.79 GiB on 02:00.0 (recorded 28908 and 29478 MiB); GTT 1.04 and 0.02 GiB (recorded 1060 and 19 MiB) (`results.jsonl` memory_record, `artifacts/sampler.log`).
- **Health:** no server exit, error response or aborted request; the guard passed before every seed (`artifacts/cells/*/guard_runs.txt`); the server was stopped normally at 12:46:20 and both cards read 16 MiB afterwards (`artifacts/after_kill.txt`).

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-18 12:29:15 | run start label=fn-vulkan-base |
| 2026-11-18 12:30:18 | server healthy |
| 2026-11-18 12:30:19 | single12k_cold start |
| 2026-11-18 12:31:54 | single12k_warm start |
| 2026-11-18 12:33:17 | x4_cold start |
| 2026-11-18 12:37:47 | x4_warm start |
| 2026-11-18 12:40:52 | interference_2x40k start |
| 2026-11-18 12:46:18 | last cell ended |
| 2026-11-18 12:46:40 | run end outcome=ok |

## Sources

All files are in this run folder: `artifacts/cells/*/bench.jsonl` (raw client rows), `artifacts/server.log`, `artifacts/sampler.log`, `artifacts/run_notes.md`, `artifacts/status.txt`, `artifacts/timeline.log`, `artifacts/cmdline.txt`, `artifacts/env_capture.txt`.
