# Run 2026-12-15-first-night-mtp-speed-cut

- Harness label `fn-iq1m-mtp-speed` of the first night harness. One server launch, one stage (`s1_speed_fn_mtp`), no retry. Times are UTC from `artifacts/timeline.log`: run start 2026-12-15T03:20:09Z, healthy 52.7 s after launch, stage 2026-12-15T03:21:03Z to 2026-12-15T03:24:43Z, run end 2026-12-15T03:25:29Z.
- Arm status `partial` (`artifacts/status.txt`); stage word `failed` (`artifacts/stage/stage_status.txt`); stage cap 4500 s. Kernel GPU events: 0 (`artifacts/kernel_events.txt` holds only its header line).
- Server: launch line in `artifacts/cmdline.txt`; build, model and draft-head lines of the log in `artifacts/server-excerpts.txt` (the full server log is not published).
- Cells in order after a 16-token warm-up request: `single12k_cold`, `single12k_warm`, `x4_cold`, `x4_warm`, `interference_2x40k` (cell times in `artifacts/timeline.log`, per-seed completion in `artifacts/cells_summary.txt`, rows in `artifacts/cells/<cell>/bench.jsonl`).
- `bench.jsonl` files are the client's rows with the field `chunk_log` (token arrival timestamps) removed for size; every other field is as recorded.
- This run is partial: the watchdog polled the live service's port instead of the test server's port and ended the run in the first `x4_cold` call (`artifacts/watch.log`, [FIX-R2.md](../../artifacts/review/FIX-R2.md)). `x4_cold` has no rows, `x4_warm` and `interference_2x40k` were not run.
- Watchdog log: `artifacts/watch.log`.
- Scrubbing: home paths replaced by `$HOME`, harness folders by `$RUN1` (first night) and `$RUN2` (rerun), the model directory by `<models>`, the build directory by `<build>`, the host name by `<host>`, the loopback address by `localhost`; nothing else was edited.
