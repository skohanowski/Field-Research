# Run 2026-11-29-run3-iq2xs-s1

- Harness run folder name: `2026-11-29-run3-iq2xs-s1`.
- Start (launch, UTC): 2026-11-29T19:17:15Z.
- Model: Qwen3.8-Flash-Next UD-IQ2_XS; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 262144 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: default 2000 ms (parameter empty).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Service flags at `-c 262144`, capacity shape then a 255k probe. Shape PASS (C1-C5). Probe: GPU hang during prefill at 19:33:12Z on PCI 01:00.0 (Vulkan0), the other card from run 1; last completed position 176,128 of 254,894 at 251.61 s; server exited. Per-batch times before the hang were 6.21 to 7.18 s per 4096 tokens from 147k tokens up to the hang (read from run 3's server log, not copied; no slowdown recorded).

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `probe255k/result.json`, `shape/result.json`, `kernel_events.txt`, `evidence/kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
