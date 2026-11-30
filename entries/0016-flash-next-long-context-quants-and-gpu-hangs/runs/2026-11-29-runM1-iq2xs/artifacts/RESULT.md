# Run M1: UD-IQ2_XS matrix arm (4 x 49,152-token slots, no --kv-unified, localhost:8401, -c 196608, SAMPLING=matrix) -- AFTER GPU HANGS ON THIS BOOT

Conditions: kernel 6.8.0-151 (repo's earlier runs 149); amdgpu lockup_timeout=2000,10000,2000,2000 confirmed at 23:01:36Z before launch (clock_check_start.txt); AFTER three GPU hangs on this boot (driver reloaded 21:04Z); guard baseline epoch 1795986250 unchanged. GPU power_dpm_force_performance_level was `auto` (0008 recorded `manual` for its runs; not changed by me).
Clock check: `date -u` 23:01:36Z at start; budget 9000 s (plan upper budget) + 15 min ends 02:06Z, before 13:30Z Mon. Launcher clock gate passed. Aider cap 3 h (10800 s timeout) also ends well before 13:30Z. The time was not tight.
Build: binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e, git HEAD 6ef57cca0890d25e883a918bfc047ce42743434f (dirty_entries=0), server build_info b12191-6ef57cca0. Entry 0008 (procedure.md) records commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191), binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e: EQUAL on commit, build string and sha256.
Deviations from 0008 command line (recorded in plan): host 0.0.0.0 -> localhost, port 8400 -> 8401, alias local-flash-next-iq2xs-vulkan, model UD-IQ2_XS (3 shards).

Launch 23:01:36Z pid 178172, healthy after 109.0 s (wait_fn rc 0; props n_ctx_per_slot 49152, slots 4, temp 0, check OK). Warm-up OK.
Fit verdict (post-load and end): PASS fits. B = {Vulkan0 25,824.86 MiB, Vulkan1 24,395.9 MiB} (limit 30,704), G peak {0: 872.1, 1: 6.1} MiB, H=832.19 MiB, no `failed to fit` warning. Sampler peak VRAM 26,036 / 24,634 MiB, GTT 885 / 19 MiB.

Cells (cells/bench_cold.jsonl, bench_warm.jsonl; medians; warm excludes primer seed 0, cache_n min 11040 on all warm rows):
- single12k_cold: first token 14.52 s, prefill 832.5 t/s, decode 30.06 t/s
- single12k_warm: first token 2.16 s, decode 30.05 t/s, cache_n 11040
- x4_cold: aggregate 18.0 t/s, per-stream decode 10.48 t/s, first token 49.09 s, prefill per stream 437.1 t/s
- x4_warm: aggregate 49.9 t/s, per-stream decode 16.70 t/s, first token 7.86 s, cache_n 11040
(some x4 streams ended with finish_reason length at the 400-token cap, as expected.)
Aider subset60 (aider/stats.txt, run.log): 38 of 60 passed within 2 tries (63.3 %), 17 on first try, malformed responses 0 (num_with_malformed 0), error_outputs 1, exhausted context 0, wall 6023 s (seconds_per_case 374.7).
Temps/power (amdsmi.csv, 5 s): max hotspot 69 C / 67 C (card0 / card1), max mem temp 56 / 52 C, max power 252 W, max gfx util 99 %. Guard margin min 52 C at end. Min MemAvailable 28.3 GiB.

Verdicts:
- Launch / load: PASS
- Kernel / guard: PASS (guard --since launch rc 0, kernel_events.txt empty, 0 DeviceLost/terminate)
- Request count: PASS (cells window server.log 36 completion requests = expected 36 = sent_requests sum 36)
- Peer contamination during aider: PASS (peers 200/200 OK in aider window; 226/226 whole run)
- Fit: PASS (fits, see above)
- Aider: 38/60 (value for comparison against M2 control)
Stop: touch stopping, SIGTERM pid 178172 at 00:55:24Z; port 8401 closed, VRAM 17.2 MB baseline both cards, guard rc 0, no docker container. amd-smi pid 177848 killed.
