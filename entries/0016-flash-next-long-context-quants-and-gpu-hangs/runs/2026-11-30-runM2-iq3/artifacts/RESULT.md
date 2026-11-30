# Run M2: UD-IQ3_XXS matrix arm, same-day control (4 x 49,152-token slots, no --kv-unified, localhost:8401, -c 196608, SAMPLING=matrix) -- AFTER GPU HANGS ON THIS BOOT

Conditions: kernel 6.8.0-151 (0008 ran on 149); amdgpu lockup_timeout=2000,10000,2000,2000 confirmed 01:05:44Z before launch (clock_check_start.txt); after three GPU hangs on this boot (driver reloaded 21:04Z); guard baseline epoch 1795986250 unchanged. power_dpm_force_performance_level `auto` (0008 recorded `manual`; not changed). M1 started 23:01:36Z, M2 launched 01:05:47Z (gap 2 h 4 min; 10 min idle on both GPUs before launch).
Clock check: `date -u` 01:05:44Z; budget 9000 s + 15 min ends 03:50Z, before 13:30Z Mon. Launcher clock gate passed.
Build: binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e, git HEAD 6ef57cca0890d25e883a918bfc047ce42743434f (dirty_entries=0), build_info b12191-6ef57cca0. Entry 0008 records the same commit, b12191 and sha256: EQUAL.
Deviations from 0008 command: host localhost, port 8401 (plan-recorded).

Launch 01:05:47Z pid 249228, healthy after 65.6 s (page cache warm). Props check OK.
Fit: PASS fits. B = {Vulkan0 28,490.91, Vulkan1 28,987.87 MiB} (limit 30,704), G peak {0: 1047.1, 1: 6.1} MiB, H=1007.44, no `failed to fit` warning. Sampler peak VRAM 28,719 / 29,242 MiB, GTT 1,060 / 19 MiB.

Cells (cells_summary.txt; medians, warm excludes primer seed 0, cache_n min 11040):
- single12k_cold: first token 14.85 s, prefill 814.5 t/s, decode 32.03 t/s
- single12k_warm: first token 2.20 s, decode 31.42 t/s
- x4_cold: aggregate 17.5 t/s, per-stream decode 11.00 t/s, first token 50.17 s
- x4_warm: aggregate 52.2 t/s, per-stream decode 17.60 t/s, first token 7.68 s
(0008 vulkan: 14.86 s / 31.9; 31.4 / 2.19 s; 17.4 / 11.3 / 50.5 s; 50.6 / 17.5 / 7.91 s.)
Aider subset60 (aider/run.log): 46 of 60 passed within 2 tries (76.7 %), 23 first try, malformed 0, error_outputs 0, exhausted context 0, wall 6133 s (seconds_per_case 391.9). 0008's IQ3 Vulkan run scored 43, 23 first try.
Temps/power (amdsmi.csv): max hotspot 70 / 68 C, max mem 56 / 54 C, max power 252 W. Guard margin min 52 C at end. Min MemAvailable 31.2 GiB.

Verdicts:
- Launch / load: PASS
- Kernel / guard: PASS (guard --since launch rc 0, kernel_events.txt empty, 0 DeviceLost/terminate)
- Request count: PASS (36 = 36 expected = sent sum 36)
- Peer contamination: PASS (203/203 in aider window, 227/227 whole run)
- Fit: PASS (fits)
- Aider: 46/60 (control)
Stop: SIGTERM pid 249228 at 03:00:01Z; port 8401 closed, VRAM 17.2 MB baseline, guard rc 0, no container; amd-smi killed.
