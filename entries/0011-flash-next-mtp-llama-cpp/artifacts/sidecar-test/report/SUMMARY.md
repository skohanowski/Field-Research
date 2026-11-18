# Flash-Next MTP sidecar run summary (written 2026-11-18T13:04:27Z; deadline 2026-11-18T18:29:13Z)

fn-vulkan-base | ok | all 5 cells complete with valid rows: single12k_cold single12k_warm x4_cold x4_warm interference_2x40k
fn-vulkan-mtp | failed | cell x4_cold rc=5 (per-conc medians across runs: conc=4: agg n/a t/s, med decode n/a t/s, TTFT p50 n/a s); cells complete: single12k_cold single12k_warm; STOP FAILED rc=2 (pid 2759413 is not a llama-server; refusing to kill) -- night aborted
fn-hip-base | skipped | night aborted: ABORT_NIGHT 2026-11-18T13:04:27Z stop of fn-vulkan-mtp failed rc=2: check GPUs/processes before anything else
fn-hip-mtp | skipped | night aborted: ABORT_NIGHT 2026-11-18T13:04:27Z stop of fn-vulkan-mtp failed rc=2: check GPUs/processes before anything else

ABORT_NIGHT: ABORT_NIGHT 2026-11-18T13:04:27Z stop of fn-vulkan-mtp failed rc=2: check GPUs/processes before anything else 

status words: ok = all planned cells complete (MTP runs: draft context created per the log and drafted and accepted tokens above zero); partial = ran, some cell rows missing/invalid, or MTP context created but zero drafted/accepted tokens; memory (VRAM/GTT per card) never changes a status, see the memory record line in each run_notes.md; failed = did not complete (absent status.txt also means failed); skipped = not started.
