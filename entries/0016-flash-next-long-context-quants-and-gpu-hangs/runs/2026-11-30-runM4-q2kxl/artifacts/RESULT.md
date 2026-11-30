# Run M4: UD-Q2_K_XL matrix arm (4 x 49,152-token slots, no --kv-unified, localhost:8401, -c 196608, SAMPLING=matrix) -- AFTER GPU HANGS ON THIS BOOT

Conditions: kernel 6.8.0-151 (0008 on 149); amdgpu lockup_timeout=2000,10000,2000,2000 confirmed 05:18:50Z before launch (clock_check_start.txt); after three GPU hangs on this boot (driver reloaded 21:04Z); guard baseline epoch 1795986250 unchanged. power_dpm_force_performance_level `auto` (0008 `manual`; not changed). Previous start 03:10:13Z; launch 05:18:52Z (10 min idle before).
Clock check: `date -u` 05:18:50Z; budget 9000 s + 15 min ends 08:04Z, well before 13:30Z Mon. Launcher clock gate passed. (Strict worst case of every timeout in the sequence, 1200 s load + 14 x 580 s cells + 3 h aider cap, is about 5.75 h and also ends before 13:30Z.)
Build: binary sha256 8f88bf1eb00350af83332c5bd6a1bae0a32e2bcec0b274d7721f5250a20bff9e, git HEAD 6ef57cca0890d25e883a918bfc047ce42743434f (dirty_entries=0), build_info b12191-6ef57cca0; entry 0008 records the same commit, b12191 and sha256: EQUAL.
Deviations from 0008: host localhost, port 8401 (plan-recorded).

Launch pid 411602, healthy after 105.7 s. Props check OK.
Fit: PASS fits. B = {Vulkan0 27,074.86, Vulkan1 26,720.9 MiB} (limit 30,704), G peak {0: 872.1, 1: 6.1} MiB, H=832.19, no `failed to fit`. Sampler peak VRAM 27,318 / 26,991 MiB, GTT 885 / 19 MiB.

Cells (cells_summary.txt; medians, warm excludes primer seed 0, cache_n min 11040):
- single12k_cold: first token 14.52 s, prefill 832.7 t/s, decode 31.02 t/s
- single12k_warm: first token 2.15 s, decode 30.30 t/s
- x4_cold: aggregate 18.2 t/s, per-stream decode 11.02 t/s, first token 49.08 s
- x4_warm: aggregate 51.0 t/s, per-stream decode 16.86 t/s, first token 7.59 s
Aider subset60: 41 of 60 passed within 2 tries (68.3 %), 12 first try, malformed 0, error_outputs 0, exhausted context 0, wall 7159 s (seconds_per_case 455.7).
Temps/power (amdsmi.csv): max hotspot 70 / 70 C, max mem 56 / 54 C, max power 252 W. Guard margin 52 C at end. Min MemAvailable 31.2 GiB.

Verdicts:
- Launch / load: PASS
- Kernel / guard: PASS (guard rc 0, kernel_events.txt empty, 0 DeviceLost/terminate)
- Request count (cells): PASS (36 = 36 = sent sum 36)
- Peer contamination during aider: UNVERIFIED. count_requests --peers: 236 of 237 samples OK in the aider window; the 07:12:37Z sample has a client-side socket localhost:41304 -> 8401 with no pid and no matching server-side line (the other four peers were the aider container pid 416002); the harness reports peer-without-pid as UNVERIFIED. Likely a closing socket, cause not established.
- Fit: PASS (fits)
- Aider: 41/60
Stop: SIGTERM pid 411602 at ~07:31Z; port 8401 closed, VRAM 17.2 MB baseline, guard rc 0, no container; amd-smi killed.
