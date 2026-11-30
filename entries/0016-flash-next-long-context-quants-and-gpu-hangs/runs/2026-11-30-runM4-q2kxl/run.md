# Run 2026-11-30-runM4-q2kxl

- Harness run folder name: `2026-11-29-runM4-q2kxl` (the folder here carries the UTC start date).
- Start (launch, UTC): 2026-11-30T05:18:52Z.
- Model: Qwen3.8-Flash-Next UD-Q2_K_XL; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 196608 (4 slots of 49152), matrix sampling (temp 0), -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: 2000,10000,2000,2000 (compute 10 s).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Matrix arm: entry 0008's Vulkan command line (4 slots of 49152 tokens, no `--kv-unified`, `--temp 0`) with the model, alias, host and port changed; timed cells and the aider subset of 60 on the same server. Build equal to entry 0008's (commit, build string and binary sha256). GPU performance level `auto` per the operator's note (0008: `manual`). Peer-traffic check during aider: UNVERIFIED; one sample at 07:12:37Z showed a client socket to the server port with no owning process and no matching server line.

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `fit_verdict_postload.out`, `fit_verdict_end.out`, `aider/stats.txt`, `cells/bench_cold.jsonl`, `cells/bench_warm.jsonl`, `cells_summary.txt`, `kernel_events.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
