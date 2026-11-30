# Run 2026-11-30-runE2-iq3-c262k-ub512-eccoff

- Harness run folder name: `2026-11-30-runE2-iq3-c262k-ub512-eccoff`.
- Start (launch, UTC): 2026-11-30T19:29:10Z (`artifacts/start.time`); healthy after 96.8 s (`artifacts/healthy.time`); server stopped 19:56:48Z (`artifacts/stop.time`).
- Model, engine, build and split: as E1 (`artifacts/invariants.txt`).
- Flags that matter here: `-c 262144 --kv-unified`, service sampling, `-b 2048 -ub 512`; the only change from E1 is the context (`artifacts/NOTE_launch.txt`, `artifacts/cmdline.txt`). 262,144 is the model's training context (`n_ctx_train = 262144` in `artifacts/server.log`).
- amdgpu: `lockup_timeout` 2000,10000,2000,2000 (compute 10 s) and `ras_enable=0`, from the kernel command line.
- ECC: off, 32,752 MiB (31.98 GiB) per card (`artifacts/vram_total_precheck.txt`, `artifacts/gecc_lines.txt`).
- Boot: boot 2 of the ECC change, after E1; no GPU hang on this boot before the run (`artifacts/RESULT.md`).

Workloads, in one launch and in this order: the 255k probe (`artifacts/probe_cmd_255k.txt`, the command of entry 0016's B5 with alias, paths, pid, launch epoch and deadline changed, `artifacts/NOTE_probe_deadline.txt`), the 190k probe (`artifacts/probe_cmd_single.txt`, E1's command), then the capacity shape (`artifacts/probe_cmd_shape.txt`).

Fit: `fit_verdict.py` compares each card's buffers with a fixed 29.98 GiB (30,704 MiB) and returned OVER (exit 1) for card 1 (30.06 GiB, 30,780.27 MiB). The operator stated the fit by hand under the plan's rule against the new 31.98 GiB (32,752 MiB) per card (`artifacts/RESULT.md`, section Fit); the tool's output lines are copied unchanged in `artifacts/fit_verdict_postload.out` and `artifacts/fit_verdict_end.out`.

Files in `artifacts/` are copies of the harness files of the same name, with local paths replaced by `<harness>`, `<models>` and `<llama.cpp-vulkan>`, the host name by `<host>`, the boot id by `<boot-id-2>` and the numeric loopback address by `localhost`: `RESULT.md` (the operator's result note), `cmdline.txt`, `start_stdout.txt`, `invariants.txt`, `NOTE_launch.txt`, `NOTE_probe_deadline.txt`, `probe_cmd_255k.txt`, `probe_cmd_single.txt`, `probe_cmd_shape.txt`, `probe255k.stdout`, `probe255k/result.json`, `probe190k.stdout`, `probe190k/result.json`, `shape.stdout`, `shape/result.json`, `fit_verdict_postload.out` and `.rc`, `fit_verdict_end.out` and `.rc`, `batch_analysis.py` and its output `batch_analysis_probe.txt` (the 255k probe; its bins stop at 200k), `sampler.log`, `kernel_events.txt` (empty), `gecc_lines.txt`, `count_requests.out`, `guard_before.txt`, `guard_end.txt`, `health_poll.log`, `healthy.time`, `wait_out.txt`, `start.time`, `stop.time`, `probe_start.time`, `probe190k_start.time`, `shape_start.time`, `clock_before_launch.txt`, `sent_requests.log`, `vram_before.txt`, `vram_total_precheck.txt`, `meminfo_at_launch.txt`.
Also published: the full server log, `artifacts/server.log` (1,338 lines, equal to the source), with the replacements above only (model path `<models>` on 3 lines, `localhost` on 1). The step times past 200k tokens and the 190k probe's step times are re-derived from it in `../../artifacts/analysis/eccoff_analysis-output.txt`.
Not copied: the request and response bodies, `slots_poll.jsonl`, `amdsmi.csv`, `peers.log` and the pid files; no figure in the entry is drawn from them.
