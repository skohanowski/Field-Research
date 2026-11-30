# Run 2026-11-30-runB5-q2kxl-c262k-ub512

- Harness run folder name: `2026-11-30-runB5-q2kxl-c262k-ub512`.
- Start (launch, UTC): 2026-11-30T10:07:33Z.
- Model: Qwen3.8-Flash-Next UD-Q2_K_XL; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 262144 --kv-unified, service sampling, -b 2048 -ub 512.
- amdgpu `lockup_timeout`: 2000,10000,2000,2000 (compute 10 s).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Service flags with `-b 2048 -ub 512` (launcher variables BATCH and UBATCH), a 255k probe (254,894 tokens, the same parameters as I1b) and the capacity shape. Counterparts: B4 (same quant at -c 229376, 2048/512; 190k probe and shape) and I1b (UD-IQ2_XS at -c 262144, 4096/1024; probe only). Single run. Per-4096 batch time 6.1 s median at 0-25k rising to 9.1 s at 225-250k; from the 2048-token step ending at 239,616 the step time rose to 11.2 to 17.2 s per 2048 tokens (about 25 to 33 s per 4096) to the end of the prompt at 254,890 (`artifacts/batch_analysis.txt`). In the shape the four streams took 1,344.1 / 1,422.8 / 1,393.3 / 1,393.8 s against 392.6 / 437.4 / 407.8 / 408.4 s in B4; the shape passed its criteria.

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `batch_analysis.txt`, `probe255k/result.json`, `shape/result.json`, `kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`. No `INSTRUCTION_NOTE.txt` exists for this run (the fit verdict was not OVER).
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, slot-poll log, devcoredumps (none occurred); they stay with the operator.
