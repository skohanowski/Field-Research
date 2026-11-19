---
status: unverified
---

# ch-b2048

Run status is `unverified`: the harness status was `ok` (`artifacts/status.txt`), every figure below was recomputed from the raw client rows and server logs by the author of this folder, and none was independently verified. Started 2026-11-19 02:56:28 UTC.

## Purpose

Agent-chain contention on llama.cpp with the control launch of entry 0012 (`-b 2048 -ub 512`): four synthetic chains of 12 turns each, run on the four slots, two seeds. One configuration of [entry 0013](../../README.md); cell names are those of [method/README.md](../../../../method/README.md) plus the cells the entry describes.

## Differences from the control and from procedure

- The launch is byte for byte the control of entry 0012 (`artifacts/cmdline.txt`); the new thing is the cell `agentic_chains` (`artifacts/harness/chain_client.py`).
- The GPU performance level was left as found (`auto` on both cards, `artifacts/env_capture.txt`).
- Each benchmark call ran in the foreground under a timeout, with a thermal guard before every seed; a 16-token warm-up request preceded the cells (`artifacts/warmup.json` where the server became healthy). The server listened on all interfaces (llama.cpp `--host 0.0.0.0`) or on the loopback address (vLLM); the client addressed it on the local host.

## Outcome

- **Server start:** healthy after 12.1 s (`artifacts/healthy.time`); model buffer 15.68 GiB, KV buffer 6.375 GiB plus 0.750 GiB for the MTP draft context, recurrent-state buffer 2.338 GiB, compute buffer 0.895 GiB; `n_batch` 2048, `n_ubatch` 512 (`artifacts/server.log`).
- **agentic_chains:** 96 of 96 rows ok; per seed wall time 871 and 828 s; 241 neighbour entries, longest neighbour gap in any entry 7.10 s, 90 entries with a gap of 3 s or more. Per-kind figures are in `results.jsonl` and in this entry's README.
- **GPU memory:** highest sysfs reading 26.79 GiB on the used card of 29.98 GiB (other card 0.02 GiB), 57 samples at 30 s.

## What is missing

- Environment captured at run time lists no amdgpu, Mesa or HIP/ROCm version and no hypervisor detail (`environment.md`).
- No model file was re-hashed.
- Not published: the benchmark client `bench_conc.py`, the prompt corpus (each row carries `prompt_sha256`), the thermal publisher and guard scripts, and the other harness scripts of the night; the raw-row folders `bench.jsonl.raw.seed*` of the chain runs duplicate `bench.jsonl`.
- The harness run note (`artifacts/run_notes.md`) and the other small files are published as written apart from path and host-name replacement (paths are `$VARIABLES`, the host name `<host>`, the loopback address `localhost`); in llama.cpp logs the separator after the minutes field of the leading timestamp was changed from `.` to `:` so the repository scan does not read it as an address.
