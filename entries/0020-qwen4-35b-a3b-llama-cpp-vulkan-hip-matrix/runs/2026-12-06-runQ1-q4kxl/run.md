# Run 2026-12-06-runQ1-q4kxl

- Harness run folder name: `2026-12-06-runQ1-q4kxl` (same as this folder). Short label in the entry: Q1.
- Launch (UTC): 2026-12-06T20:32:17Z (`artifacts/start.time`).
- Purpose: the first attempt, on the build of entries 0008 and 0016, to serve Qwen4-35B-A3B UD-Q4_K_XL with entry 0016's M-arm server flags (4 slots of 49,152 tokens, `-b 4096 -ub 1024`, temperature 0, reasoning off).
- Engine: llama.cpp Vulkan, commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191; one local patch commit for tool-argument and JSON-schema parsing, per the operators' RESULT.md files; the upstream base of that commit is not named in them), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e; the same commit, build string and binary hash as 0016's M runs.
- Model: Qwen4-35B-A3B UD-Q4_K_XL, 2 shards, `general.architecture` = `qwen4exp` (server.log line 24), `tokenizer.ggml.pre` = `qwen4` (line 75).
- Conditions: GPU ECC off, 32,752 MiB (31.98 GiB) per card (`artifacts/invariants.txt` device list), amdgpu `lockup_timeout` 2000,10000,2000,2000 per the operator's note, same boot as the later runs of this entry (guard baseline epoch 1796063557 in `artifacts/invariants.txt`).

## What happened
The launcher exited with rc 13 (`artifacts/start_stdout.txt`: expected exactly one llama-server after launch, found none). The server log ends, 0.31 s into its own clock, with `error loading model: error loading model vocabulary: unknown pre-tokenizer type: 'qwen4'`, `failed to load model` and `exiting due to model loading error` (`artifacts/server.log`, last lines). The same error is logged once earlier, at 0.19 s, during the memory-fit step. No server was left running, no cells, no aider run, no fit verdict and no medians exist for this arm (RESULT.md: ABORTED at launch). The production Flash-Next server, stopped for this arm, was restarted afterwards (health 200 at 20:48:47Z, `artifacts/restore.log`).

The operators then built upstream llama.cpp b13035 (commit 8e821c7292c94a291e9b8e8ae4b4bf0debcb0e5b) for Vulkan and HIP and ran the six arms of this entry on it. Whether the missing local patch commit matters for these runs was not examined.

## Files
`artifacts/`: RESULT.md (operator note), server.log (whole, 112 lines), invariants.txt, start_stdout.txt, start.time, launch_epoch.txt, guard_before.txt, vram_before.txt, restore.log (the production server's restart after this attempt; no verification.md, because there is nothing to recompute). Not copied: amd-smi samples, meminfo.
`environment.md`: not captured at run time (see the file).
