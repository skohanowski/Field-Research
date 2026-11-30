# Run 2026-11-29-run1-iq3-a0

- Harness run folder name: `2026-11-29-run1-iq3-a0`.
- Start (launch, UTC): 2026-11-29T18:17:23Z.
- Model: Qwen3.8-Flash-Next UD-IQ3_XXS; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 196608 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: default 2000 ms (parameter empty).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: first run on this boot (no earlier hang on this boot).

Service flags at the production context (`-c 196608 --kv-unified`, 4 slots), 190k probe. GPU hang during prefill: kernel `ring comp_1.2.0 timeout` on PCI 02:00.0 (Vulkan1) at 18:29:54Z, ring reset, server `ErrorDeviceLost`, server exited. Last completed prefill position 102,400 of 188,881 tokens at 647.08 s (server.log print_timing). Fit verdict OVER VRAM: card 1 buffers 31146.30 MiB > 30704 MiB. Started before the harness had passed its review gate (per the session notes, not this run's files). A devcoredump was saved by the operator (binary, not published).

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict.out`, `probe190k/result.json`, `kernel_events.txt`, `evidence/kernel_events.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
