# Run 2026-11-29-runI1-iq2xs-c262k-t10

- Harness run folder name: `2026-11-29-runI1-iq2xs-c262k-t10`.
- Start (launch, UTC): 2026-11-29T21:14:35Z.
- Model: Qwen3.8-Flash-Next UD-IQ2_XS; engine llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; both cards, `--split-mode layer`, 4 slots.
- Flags that matter here: -c 262144 --kv-unified, service sampling, -b 4096 -ub 1024.
- amdgpu `lockup_timeout`: 2000,10000,2000,2000 (compute 10 s).
- ECC: on (GECC enabled), 30704 MiB (29.98 GiB) per card.
- Flag: after a GPU hang on this boot.

Repeat of run 3 with `GGML_VK_PERF_LOGGER=1`. The server aborted during its warm-up run at load (`GGML_ASSERT(ctx->compute_ctx.expired())` in the perf-logger block of ggml-vulkan.cpp); no request was sent; no kernel event. Not a GPU hang. Per-operation GPU timings were therefore never recorded.

`artifacts/RESULT.md` is the operator's own result note for this run. Files in `artifacts/` are copies of the harness files of the same name with local paths, the host name and the boot id replaced by placeholders and the loopback address written `localhost`: `RESULT.md`, `invariants.txt`, `invariants_extra.txt`, `kernel_events.txt`, `AFTER_GPU_HANG_FLAG.txt`.
Not copied: server.log, sampler.log, amd-smi samples, request and response bodies, devcoredumps; they stay with the operator.
