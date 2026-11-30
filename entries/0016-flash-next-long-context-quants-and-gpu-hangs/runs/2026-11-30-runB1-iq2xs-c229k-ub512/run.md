# Run 2026-11-30-runB1-iq2xs-c229k-ub512

- Harness run folder name: `2026-11-30-runB1-iq2xs-c229k-ub512`.
- Start (launch, UTC): 2026-11-30T07:33:05Z.
- Model: Qwen3.8-Flash-Next UD-IQ2_XS; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 229376 --kv-unified, service sampling, -b 2048 -ub 512.
- amdgpu `lockup_timeout`: 2000,10000,2000,2000 (compute 10 s).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Service flags with `-b 2048 -ub 512` (launcher variables BATCH and UBATCH), 190k probe and the capacity shape. Counterpart at 4096/1024: run 2 (same quant and context at 4096/1024, 2 s timeout). Per-4096 batch time 6.2 s median at 0-25k to 8.9 s at 175-200k, max 8.98 s; no step change. Compute buffers 1,799.9 / 1,850.9 MiB plus host 1,004.1 MiB against 3,654.3 / 3,816.2 MiB plus host 1,955.6 MiB for run 2 (server.log of each, per the operator's table).

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `batch_analysis.txt`, `run2_batch_analysis_derived.txt`, `probe190k/result.json`, `shape/result.json`, `kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
