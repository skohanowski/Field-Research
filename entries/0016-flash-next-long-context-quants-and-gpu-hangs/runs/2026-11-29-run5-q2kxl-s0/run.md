# Run 2026-11-29-run5-q2kxl-s0

- Harness run folder name: `2026-11-29-run5-q2kxl-s0`.
- Start (launch, UTC): 2026-11-29T20:50:51Z.
- Model: Qwen3.8-Flash-Next UD-Q2_K_XL; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 229376 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: default 2000 ms (parameter empty).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Service flags at `-c 229376`, 190k probe. GPU hang during prefill at 20:58:09Z on PCI 01:00.0 (Vulkan0); last completed position 110,592 of 188,881 at 344.31 s (the next batch, to 114,688, did not complete); prefill about 320-330 t/s against 703 t/s for run 4. Shape not run (hard stop).

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `probe190k/result.json`, `kernel_events.txt`, `evidence/kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
