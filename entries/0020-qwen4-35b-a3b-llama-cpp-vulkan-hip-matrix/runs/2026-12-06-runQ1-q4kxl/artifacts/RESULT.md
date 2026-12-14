# Run Q1: Qwen4-35B-A3B UD-Q4_K_XL matrix arm -- ABORTED at launch (model failed to load)

Launch 2026-12-06T20:32:17Z (start.time, launch_epoch.txt). Launcher start_fn_vulkan.sh exited rc=13 (start_stdout.txt: expected exactly one llama-server after launch, found none).
server.log: general.architecture = qwen4exp (line 24); then "error loading model vocabulary: unknown pre-tokenizer type: qwen4" and "failed to load model" (0.00.310 s, last lines of server.log). Binary sha256 8f88bf1eb003... (invariants.txt), the same build as M1 (b12191-6ef57cca0). No cells, no aider, no fit verdict, no medians: not run.
GPU ECC off this boot (32,752 MiB per card, amd-smi csv vram_total); M1 had ECC on (30,704 MiB).
Service flashnext.service was stopped at 2026-12-06T20:32:02Z for this arm and is still stopped. amd-smi capture (amdsmi.csv) stopped; no llama-server, no container, port 8401 closed, VRAM 16 MiB per card.
