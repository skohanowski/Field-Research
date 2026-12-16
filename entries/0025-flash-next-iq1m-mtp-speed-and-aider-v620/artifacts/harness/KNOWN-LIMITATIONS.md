(Published copy; a path to a private script was replaced by a description.)

# KNOWN-LIMITATIONS.md : fn-mtp-min-20261214

None of these is changed by this harness, and each was present on the nights already run (think07-aider-20261212-r2 and earlier). They are listed, not fixed (minimal diff). Line numbers are in this folder.

1. Restore wait reads fewer gap markers than the live start script: run_all.sh:116-118 reads only `$MARKER` (this harness's LAST_START); the live service's start script, line 69, lists five (arms, flashnext C2, matrix-20261109, matrix-20261129, run LAST_START).
2. Restore can die on a broken output pipe: its `echo` lines (run_all.sh:105-135) write to run_all.sh's stdout; if that is piped to a reader that exits, SIGPIPE can end the restore early. The operator must not pipe run_all.sh output.
3. Helper scripts refuse to load after the deadline: start_fn_vulkan.sh:155-165 (check_clock, deadline DEADLINE_UTC at :48) and common.sh:16-22 (clock window). A late start is refused, not shortened.
4. Evidence capture is unbounded and runs before the load is stopped on a guard trip: env_capture.sh calls (run_vllm_tp1.sh:293, :297) and trip handling (:261-262, :311) have no time limit of their own.
5. Aider request sampler overrides are checked only as far as the recorded check goes: aider_capture.py (header, :3) and run_vllm_tp1.sh:173-178 (PARAMS_VERIFIED / REQUEST_PARAM_MISMATCH); for llama.cpp arms the sampler values come from the launch flags and the server-side proof (run_vllm_tp1.sh:72, aider_stage_report.py:96-97), not from each request.
6. Weight identity is by the recorded check only: arm_weights_ok (common.sh) and check_verify (start_fn_vulkan.sh) read VERIFY.md; VERIFY.md was written from existing OK lines of <models>/UD-IQ1_M/DOWNLOAD-VERIFY.txt, nothing was re-hashed. The IQ1_M third shard is a hard link to the UD-IQ2_XS third shard (hashed OK against the publisher digest).
7. A speed cell's inner timeout is not told apart from the stage cap: cells.sh:103 (`timeout $SEED_TIMEOUT`, 580 s, 1500 s for interference_2x40k) ends a seed the same way a stage cap does; run_vllm_tp1.sh:119 reports `cap_reached` for the stage with the stage cap text.
8. A cut or partially complete arm is `partial`, not `ok` (run_vllm_tp1.sh:357-358); a2_gate (common.sh:208) therefore skips both MTP aider arms after any partial MTP speed stage.
9. Per-arm sampler: the base and MTP aider arms share one sampler table (common.sh:195-196); nothing checks that an MTP arm accepted the same sampler values beyond item 5.
10. Start spacing: arms start at least 900 s after the previous server start (run_all.sh:156-160, start_fn_vulkan.sh gap check); the time is spent inside the window and counts against the cap arithmetic only through the second admission check (run_all.sh:161).
11. Comment text in the copied scripts (headers of start_fn_vulkan.sh, run_all.sh, common.sh) still describes earlier nights and quants (for example "13:30 UTC 2026-11-30" at start_fn_vulkan.sh:155); the code was not altered for that.
12. The drafting proof (drafting_proof.py) judges client records only; server-log draft lines of an MTP arm are copied as evidence and judge nothing (run_vllm_tp1.sh:184).
