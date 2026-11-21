# fp8 KV-cache retry night: six vLLM runs N1 to N6 on one Radeon Pro V620

## 1. Purpose
- vLLM 0.31.0+rdna (image `blivioniag/vllm-rdna:v0.31.0-extras`), model Qwen3.8-27B GPTQ-4bit, GPU1, tensor parallel 1, one launch per run, no retry.
- The night finds out which lever lets MTP boot and serve a batch of four on ROCM_ATTN, whether fp8 KV works with MTP, and what it costs.
- The harness draws no verdict. It records figures, and it proves the configuration of every run from the run's own logs.

## 2. The six runs
Order is priority and run order. Knobs, estimates, caps, cells and times are printed by `./run_all.sh --dry-run`; the table behind them is `RUNS` in `common.sh`.
- N1 `vllm-n1-kv16-len12800-cgnone`: with the CUDA graphs off, does a 16-bit MTP run boot and serve a batch of four? Is the boot abort specific to graph capture?
- N2 `vllm-n2-kv16-len49152-nomtp`: with 16-bit KV and no MTP, is the slow decode of the earlier fp8 no-MTP run the generic backend or fp8?
- N3 `vllm-n3-kv16-len12800-hwq1`: with one hardware queue (`GPU_MAX_HW_QUEUES=1`), does a 16-bit MTP run keep its graphs and boot?
- N4 `vllm-n4-fp8-len12800-tritonattn`: does TRITON_ATTN give fp8 KV with MTP on one card, and how fast?
- N5 `vllm-n5-fp8-len12800-rocm`: does fp8 KV with MTP boot and serve on ROCM_ATTN with the recipe that worked (section 3)?
- N6 `vllm-n6-fp8-len48000-best`: the same at a 48000-token length with the extra cell `single40k_cold`.

## 3. Recipe rule (N5 and N6)
`run_all.sh` decides the recipe right before N5 and N6 would start (`choose_recipe` in `common.sh`) from the earlier runs' own `status.txt` and `cells_summary.txt`, and records it in `recipe_decisions.txt`.
- N5: `hwq1` if N3 worked; else `cgnone` if N1 worked; else N5 is recorded skipped.
- N6: N5's recipe if N5 worked; else `triton` (TRITON_ATTN) if N4 worked; else N6 is recorded skipped. N6 uses length 48000.
- worked = status ok or partial AND the cells `single12k_cold` and `batch4_cold` both finished with rc=0 (`run_worked`). A run that is failed, skipped or lacks either cell did not work.
- A recipe is never guessed and never taken from the caller's environment: the run script accepts one only from the sequencer (section 6).

## 4. Owner decisions (2026-11-21, final)
- 900 s watchdog no-progress limit for the cell `single40k_cold` only (`hang_limit_for`); every other cell keeps 300 s.
- 600 output tokens for `batch4_cold`.
- The risk that the batch-of-four proof reports UNPROVEN on a healthy run is accepted: no `ignore_eos`, no `min_tokens`, no weaker proof tier.
- `batch4_cold` runs in every MTP run.
- The strict "worked" rule of section 3 (status ok or partial AND both cells rc=0).
- N6 at 48000 with N5's recipe, else TRITON_ATTN if N4 worked, else skipped.
- Window: not before 2026-11-21T04:00:00Z, deadline 2026-11-23T12:00:00Z; no time-of-day restriction.

## 5. Accepted limits (read before comparing figures)
- The batch-of-four proof (`assert_run.py --need-batch4`) needs one whole 10 s stats tick with four running requests inside the shared decode window of the four streams; it can report UNPROVEN on a healthy run, and the run then ends failed.
- N2 and the earlier fp8 no-MTP run differ in the KV dtype and in the derived attention block size, so a difference between them is not attributable to fp8 alone. `summarize.py` prints both block sizes.
- N4 makes two changes against the baseline launch (backend and KV dtype).
- `GPU_MAX_HW_QUEUES` is proven to reach the container (`docker inspect`), not to be used by the HIP runtime.
- If the docker daemon itself hangs, no step can guarantee the container stops before the deadline: `ensure_stopped` then writes `ABORT_NIGHT` and records `STOP UNCONFIRMED` in `SUMMARY.md`.

## 6. Standing constraints and what enforces them
- One inference server at a time: `assert_one_server` (`common.sh`), checked by `run_vllm.sh`; the runs are strictly sequential.
- At least 900 s between server starts: `spacing_remaining`, waited out in `run_all.sh` and enforced again in `run_vllm.sh`.
- Thermal guard: `guard_on.sh`, run by `watch.sh`, `cells.sh`, `run_vllm.sh` and, while stopping, `stop_guard_due`; a trip writes `THERMAL_TRIP` and `run_all.sh` aborts the night.
- Window and deadline, worst case included: `gate_check`; `do_run` skips a run unless start + cap + `STOP_MARGIN_S` (the sum of the sequencer grace, the kill-after and `ENSURE_STOP_S`) fits before the deadline; the dry run shows the worst-case chain.
- The `--execute` gate: `run_all.sh --execute` is the only start path. `run_vllm_fp8.sh` and `run_vllm.sh` call `seq_context_ok` and refuse (exit 3) unless `run_all.sh` holds `.run_all.lock` and has written `.seq_current` for exactly that run and recipe.
- The marker gate: `vllm_owner_ok` in `precond`, `do_run`, `run_vllm_fp8.sh` and `run_vllm.sh`. The file `OWNER_OK_VLLM_STATE_WRITES` is created only by the owner-authorised start step, never by the harness.
- Fail closed: every proof is from the run's own logs (`assert_run.py`, `config_status.sh`); an unreadable or absent input is UNPROVEN, an absent `status.txt` is failed.
- A single start of `run_all.sh`: `flock` on `.run_all.lock`.

## 7. Start
The owner creates `OWNER_OK_VLLM_STATE_WRITES` in this folder, then runs once:
`cd $RESULTS_RETRY && setsid nohup ./run_all.sh --execute > run_all.console.log 2>&1 < /dev/null &`

## 8. Stop
- `echo "operator stop" > $RESULTS_RETRY/ABORT_NIGHT`. No further run starts; the file is checked before each run and every 60 s in the spacing wait.
- To end the current run now, also `docker stop vllm-v031`. The watchdog trips `server_died`, `stop_vllm.sh` completes, and the remaining runs are recorded skipped.

## 9. Read
- `SUMMARY.md`: one line per run with its status word (ok, partial, failed, skipped, skipped_owner_pending) and the legend.
- `SUMMARY_TABLE.txt`: the figures per run (`summarize.py`).
- `recipe_decisions.txt`: what the recipe rule chose for N5 and N6, and why.
- `<run>/status.txt`: status and reason of one run; `<run>/config_assert.txt`: the configuration proof.
