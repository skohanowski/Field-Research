---
status: unverified
---

# Run 2026-11-08-tp2: vLLM 0.31.0+rdna, TP2, MTP with 2 drafts

Four container starts were needed; the first three failed before serving, and only the fourth (04:12:00Z) produced measurements. The measured cells are three single-stream cold decodes, one four-stream warm run and two interference runs. No aider, OpenCode, cold four-stream or single-stream warm cell was run. Every measured figure is `unverified`.

## Purpose

Measure Qwen3.8-27B GPTQ 4-bit on vLLM 0.31.0+rdna with the model split across both GPUs (tensor parallel 2) and the model's multi-token-prediction head drafting two tokens per step.

## Differences from procedure

- **Launch fixes.** The stock launch script did not start in this container. Three changes were made before it started (details in the entry README and `artifacts/launch-diff-as-run.txt`): preloading the system `libamd_smi` so that torch sees two devices, `VLLM_RDNA_AR=0` because HIP reports no peer access between the two GPUs, and `--kv-cache-dtype auto` (fp16 KV) because `int8` is not a valid choice in this release and `fp8` is rejected by the `RDNA_ATTN` backend.
- **KV cache dtype.** fp16 here; an earlier vLLM 0.27.1 reference used int8 KV. Image, day and KV dtype all differ from that reference, so no comparison with it is made.
- **Cells.** `single12k_cold` follows the protocol (seeds 0, 1, 2; 600 output tokens). `x4_warm` is one call with two runs (run 0 primes, run 1 is measured), not three measured seeds. `interference_2x40k_cold` is not a protocol cell. `single12k_warm`, `x4_cold`, `aider_polyglot_subset60` and `opencode_probes` were not run.
- **Prompt sizing.** Prompts were sized with a characters-per-token ratio (0.27) and `--no-think`; the server counted 11402 to 11411 tokens for the nominal 12000 and 37442 to 37449 for the nominal 40000.
- **Start-to-start gap.** Container starts were 1 min 7 s apart (03:40:39 and 03:41:46) and about 15 min apart afterwards (03:56:55, 04:12:01, 04:32:21). The protocol's 900 s rule is met from the third start on (15 min 9 s, 15 min 6 s and 20 min 20 s); the second start, a failed launch, is 1 min 7 s after the first. Thermal snapshots precede the starts at 03:40:31, 03:56:55 and 04:12:00; the report's statement that a guard ran before each seed cannot be checked against a saved guard log (`watchdog.log` is empty).

## Outcome

Unit note: amd-smi labels VRAM `MB`; the repository reads those values as MiB. `results.jsonl` therefore holds `vram_used_gib_gpu0/1` = 27675 / 1024 = 27.03 GiB (the old key was `vram_used_mb_gpu0/1`, 27675).

Failures first:

- **Launch attempt 1 (03:40:39Z): aborted.** `--kv-cache-dtype int8` rejected at argument parsing (`artifacts/attempt1-int8-error.log`).
- **Launch attempt 2 (03:41:46Z): aborted.** The rdna all-reduce initialisation failed on peer access, then `invalid device ordinal` killed the workers (`artifacts/attempts-2-3-errors.txt:2-5`).
- **Launch attempt 3 (03:56:55Z): aborted.** `RDNA_ATTN` rejected the fp8 KV cache (`artifacts/attempts-2-3-errors.txt:8-10`).

Measured, all `unverified` (`results.jsonl`):

- **Boot (attempt 4).** Application startup completed 04:23:20Z, 11 min 20 s after launch; engine initialisation took 592.40 s, 480.49 s of it in the first profiling and warm-up run (the run report attributes the boot time to the first compile; the state of the compile cache before this start is not recorded). KV cache 395,450 tokens (13.79 GiB available per GPU); 27,675 MB of VRAM in use on each GPU after boot (`artifacts/boot-excerpt.txt`, `artifacts/vram-after-boot.txt`).
- **`single12k_cold`.** First token 15.20 s (15.17 to 15.22), decode 44.37 t/s (43.84 to 44.83), three seeds; every reply ended with finish reason `stop` after 402 to 477 tokens.
- **`x4_warm`.** Aggregate 68.65 t/s over 21.8 s for four streams, per-stream decode median 24.72 t/s (18.07 to 29.20), first token median 4.88 s; every row reused 10400 cached prompt tokens. One measured run.
- **`interference_2x40k_cold`.** A second 37.4k-token prompt arrived when the first stream produced its first token. The second stream's first token took 76.53 s (seed 0) and 75.83 s (seed 1); during that time the first stream decoded at 0.25 t/s, and its overall decode rate was 5.30 and 4.86 t/s. The second stream decoded at 28.29 and 27.24 t/s.
- **Draft acceptance, whole run.** 3586 of 5052 drafted tokens accepted (0.710); mean acceptance length 2.42; per-position acceptance 0.812 and 0.608.
- **Thermal.** Highest values at the snapshots taken before and after each cell: junction 53 C, memory 64 C, 117 W per GPU. The throttle state was not captured. The run report states that no kernel-log alert occurred; the only kernel-log file saved was taken at 03:39Z, before the measurements (`artifacts/thermal-snapshots.txt`).

## Timeline (UTC, 2026-11-08)

| Time | Event | Source |
|---|---|---|
| 03:40:39 | Container start 1 | `artifacts/image-digest.txt:1` |
| 03:41:46 | Container start 2 | `artifacts/image-digest.txt:2` |
| 03:56:55 | Container start 3 | `artifacts/image-digest.txt:3` |
| 04:12:00 | Container start 4 (launch marker), digest line 04:12:01 | `artifacts/launch-marker.txt`, `artifacts/image-digest.txt:4` |
| 04:23:20 | Application startup complete | `artifacts/boot-excerpt.txt` |
| 04:23:50 | `single12k_cold` seed 0 starts | `artifacts/launch-args-as-run.json`, `artifacts/thermal-snapshots.txt` |
| 04:25:12 | `x4_warm` starts | `artifacts/thermal-snapshots.txt` |
| 04:26:09 | `interference_2x40k_cold` seed 0 starts | `artifacts/thermal-snapshots.txt` |
| 04:29:10 | `interference_2x40k_cold` seed 1 starts | `artifacts/thermal-snapshots.txt` |
| 04:32:04 | End of the measured cells (`V1_end` snapshot) | `artifacts/thermal-snapshots.txt` |

The server of this run was replaced by the one of the no-MTP configuration, container start 5 at 04:32:21Z, which belongs to the no-MTP run ([2026-11-08-tp2-no-mtp](../2026-11-08-tp2-no-mtp/run.md)). How and when this container was stopped is not recorded.

## Sources

`results.jsonl`; `artifacts/client-rows.jsonl` (client rows with the per-chunk timing log removed); `artifacts/bench-output.txt`; `artifacts/metrics-excerpt.txt`; `artifacts/boot-excerpt.txt`; `artifacts/attempts-2-3-errors.txt`; `artifacts/attempt1-int8-error.log`; `artifacts/image-digest.txt`; `artifacts/thermal-snapshots.txt`; `artifacts/launch-args-as-run.json`; `artifacts/launch-diff-as-run.txt`; `artifacts/bench-commands.txt`.
