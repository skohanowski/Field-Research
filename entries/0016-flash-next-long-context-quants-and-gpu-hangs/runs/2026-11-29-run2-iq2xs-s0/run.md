# Run 2026-11-29-run2-iq2xs-s0

- Harness run folder name: `2026-11-29-run2-iq2xs-s0`.
- Start (launch, UTC): 2026-11-29T18:50:56Z.
- Model: Qwen3.8-Flash-Next UD-IQ2_XS; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 229376 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: default 2000 ms (parameter empty).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Service flags at `-c 229376`, 190k probe and the 2x90k+2x24k capacity shape. Probe PASS. Shape: first turns 4/4 (12/12 needles), C1, C2, C3, C5 PASS; C4 reported FAIL by the script because the s2_big follow-up answer was cut at the 64-token limit before its closing brace; all four follow-ups reused the cache (cache_n 88993/89102/22820/23340, prompt_n 22). The probe was later changed (follow-up limit 256, truncated answer = UNVERIFIED); that change passed an internal review only.

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict.out`, `probe190k/result.json`, `shape/result.json`, `kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
