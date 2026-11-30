# Run M3: UD-Q2_0 matrix arm (4 x 49,152-token slots, no --kv-unified, localhost:8401, -c 196608, SAMPLING=matrix) -- AFTER GPU HANGS ON THIS BOOT

Conditions: kernel 6.8.0-151 (0008 on 149); amdgpu lockup_timeout=2000,10000,2000,2000 confirmed 03:10:11Z before launch (clock_check_start.txt); after three GPU hangs on this boot (driver reloaded 21:04Z); guard baseline epoch 1795986250 unchanged. power_dpm_force_performance_level `auto` (0008 recorded `manual`; not changed). Previous start 01:05:47Z, this launch 03:10:13Z (10 min idle before).
Clock check: `date -u` 03:10:11Z; budget 9000 s + 15 min ends 05:55Z, before 13:30Z Mon. Launcher clock gate passed.
Build: binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e, git HEAD 6ef57cca0890d25e883a918bfc047ce42743434f (dirty_entries=0), build_info b12191-6ef57cca0; entry 0008 records the same commit, b12191 and sha256: EQUAL.
Deviations from 0008: host localhost, port 8401 (plan-recorded). Q2_0 loaded on b12191 (the plan's load-failure risk did not occur).

Launch 03:10:13Z pid 319847, healthy after 55.1 s. Props check OK.
Fit: PASS fits. B = {Vulkan0 23,246.73, Vulkan1 21,936.53 MiB} (limit 30,704), G peak {0: 872.1, 1: 6.1} MiB, H=832.19, no `failed to fit`. Sampler peak VRAM 23,479 / 22,195 MiB, GTT 885 / 19 MiB.

Cells (cells_summary.txt; medians, warm excludes primer seed 0, cache_n min 11040):
- single12k_cold: first token 14.48 s, prefill 834.6 t/s, decode 32.06 t/s
- single12k_warm: first token 2.18 s, decode 31.43 t/s
- x4_cold: aggregate 18.3 t/s, per-stream decode 11.27 t/s, first token 49.04 s
- x4_warm: aggregate 50.7 t/s, per-stream decode 17.38 t/s, first token 8.06 s
Aider subset60: 37 of 60 passed within 2 tries (61.7 %), 19 first try, malformed 0, error_outputs 1, exhausted context 0, wall 6397 s (seconds_per_case 415.6).
Temps/power (amdsmi.csv): max hotspot 69 / 68 C, max mem 56 / 54 C, max power 252 W. Guard margin 54 C at end. Min MemAvailable 31.3 GiB.

Verdicts:
- Launch / load: PASS
- Kernel / guard: PASS (guard rc 0, kernel_events.txt empty, 0 DeviceLost/terminate)
- Request count: PASS (36 = 36 = sent sum 36)
- Peer contamination: PASS (212/212 in aider window, 235/235 whole run)
- Fit: PASS (fits)
- Aider: 37/60 (control M2 46; see M2)
Stop: SIGTERM pid 319847 at ~05:08:35Z; port 8401 closed, VRAM 17.2 MB baseline, guard rc 0; amd-smi killed.
