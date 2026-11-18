# Overnight run summary 2026-11-18 (written 2026-11-18T00:22:22Z; deadline 2026-11-18T12:00:00Z)

v27-1gpu | ok | all 6 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k
v27-2gpu | ok | all 6 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k
h27-1gpu | ok | all 6 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k
vllm-27b-tp2 | ok | all 5 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm
h27-2gpu | ok | all 5 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm
fn-vulkan-mtp | failed | watchdog server_died: server process/container gone while the run was active; MTP not supported or rejected (server died during load, wait exit 14; log lines kept in mtp_log_lines.txt)
fn-hip-mtp | failed | watchdog server_died: server process/container gone while the run was active; MTP not supported or rejected (server died during load, wait exit 14; log lines kept in mtp_log_lines.txt)

status words: ok = all planned cells complete; partial = ran, some cell rows missing/invalid; failed = did not complete (absent status.txt also means failed); skipped = not started.
