# Run 2026-11-29-runI1b-iq2xs-c262k-t10

- Harness run folder name: `2026-11-29-runI1b-iq2xs-c262k-t10`.
- Start (launch, UTC): 2026-11-29T21:31:07Z.
- Model: Qwen3.8-Flash-Next UD-IQ2_XS; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 262144 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: 2000,10000,2000,2000 (compute 10 s).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Repeat of run 3 without the perf logger, 255k probe only, under the 10 s compute timeout: PASS. Per-4096 batch time about 5-6.6 s to about 152k, then 20.6 s from the batch ending at 155,648 and 21-32 s to the end; card 0 VRAM moved between about 29,655 and 29,970 MiB and card 0 GTT rose from 2,597 to 3,093 MiB in that phase (sampler.log, not copied).

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `batch_analysis.txt`, `probe255k/result.json`, `kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
