# Run fn-vulkan-mtp

- started: 2026-11-18T00:05:36Z  cap: 96 min (2 x 48 min estimate)  deadline: 2026-11-18T12:00:00Z
- config: backend=vulkan gpus=2 mtp=on sdma=default alias=local-flash-next-iq3-vulkan model=$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf (key fn)
- planned cells: warmup single12k_cold single12k_warm x4_cold x4_warm interference_2x40k
- GPU performance level is left as found; the value is in env_capture.txt
- unknowns resolved at run time and where they are recorded: Vulkan/HIP device index vs card -> vk_devices.txt, invariants.txt, device_resolution.txt (VRAM growth per card); MTP active -> device_resolution.txt + server.log; fit/OOM -> server.log, status


mtp evidence (server.log): 0 init line(s), 1 'creating MTP draft context' line(s); this llama.cpp build has no 'draft-mtp: statistics' log line (checked with strings on libllama-common.so and libllama-server-impl.so of both builds), so drafted-token evidence is only draft_n > 0 in the result rows (see below for 27B-fn runs)
MTP draft context created (server.log 'creating MTP draft context' lines: 1): yes
result rows with drafted tokens above zero (field draft_n in cells/*/bench.jsonl): 0 of 0 rows have draft_n > 0 (no rows)

## Outcome (2026-11-18T00:07:21Z)
status: failed
reason: watchdog server_died: server process/container gone while the run was active; MTP not supported or rejected (server died during load, wait exit 14; log lines kept in mtp_log_lines.txt)
