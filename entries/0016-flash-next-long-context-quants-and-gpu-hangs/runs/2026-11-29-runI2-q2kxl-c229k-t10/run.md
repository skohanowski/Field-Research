# Run 2026-11-29-runI2-q2kxl-c229k-t10

- Harness run folder name: `2026-11-29-runI2-q2kxl-c229k-t10`.
- Start (launch, UTC): 2026-11-29T22:01:22Z.
- Model: Qwen3.8-Flash-Next UD-Q2_K_XL; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 229376 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: 2000,10000,2000,2000 (compute 10 s).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Repeat of run 5, 190k probe only, under the 10 s timeout: PASS. Per-4096 batch time 4.8 s median at 0-25k, 16.1-24.7 s at 25-150k, 35.6-37.3 s at 150-200k, max 50.3 s.

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `batch_analysis.txt`, `probe190k/result.json`, `kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
