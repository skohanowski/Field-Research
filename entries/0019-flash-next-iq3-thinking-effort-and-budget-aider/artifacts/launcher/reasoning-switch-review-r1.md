# REASONING switch review, round 1 (read-only, 2026-11-30)

Scope: <harness>/start_fn_vulkan.sh vs .pre-reasoning-20261130; tests/test_launcher_count.sh vs .pre-reasoning-20261130 (6a-6e); runs/2026-11-30-runR0-iq3-reasoning-smoke/.
Method: scratch copies in a `mktemp -d` dir (R/MX remapped to the scratch dir with a stub binary and an old LAST_START, because the real gap marker 1796073379 was < 900 s old and `--dry-run` would die 15). The scratch dir was removed by its exact path afterwards. Nothing was started and the real tree was not modified.

## Claims

1. **Off is byte-for-byte unchanged: CONFIRMED.** I ran old and new `--dry-run` with identical env for SAMPLING matrix/service x KV_UNIFIED 0/1. The full stdout+stderr is identical (`cmp`) for REASONING unset and for `off`. Dry-run is side-effect free: start_fn_vulkan.sh:181-185 returns before mkdir (190) and before the LAST_START write (216). `${REASONING-off}` (137) defaults only when unset, so an empty value is rejected.
2. **On: CONFIRMED.** The token diff of old vs on is matrix `off->on, 0->-1, none->deepseek` and service `off->on, 0->-1` (service already had deepseek, start_fn_vulkan.sh:158). The M2 cmdline.txt vs R0 cmdline.txt differ in exactly those 3 tokens (binary, model, alias, ctx, np, b/ub, temp 0 are all identical).
   - Service `on` keeps `-n 8192` (158). That cap now includes thinking tokens, so a long think can end with finish_reason=length and empty content. The setting is acceptable for the service but should not be used for the aider arm.
   - Outside the launcher: R0 invariants.txt shows the devices at 32752 MiB vs 30704 MiB in M2. R0 ran on the ECC-off state (cf. runE1/E2) and on another boot, so an "M2 repeated with thinking" run is not a single-variable comparison unless that is recorded.
3. **Invalid values refused first: CONFIRMED.** The case statement at 138 runs after the required-env loop (134-136) and before the clock gate (172), hf/port/verify/gap (173-179), mkdir (190) and LAST_START (216).
4. **Recorded: CONFIRMED.** `reasoning=` is on invariants line 1 and in launch_env (199-200), with the cmdline from /proc (228). No downstream script parses these lines: wait_fn.sh, count_requests.sh, fit_verdict.py and cells_fn.sh have no invariants parser apart from wait_fn's props append, and cells_fn.sh:53 already accepts reasoning_content. There is no cross-run invariants comparator, so nothing silently accepts the field, but nothing checks it either (see H1).
5. **Tests are non-vacuous: CONFIRMED** (scratch copy of the test pointed at a scratch MX):
   - Mutation "on emits nothing" (RSN=()): 6b1, 6b2 and 6b3 FAIL.
   - Mutation "off budget 0 -> -1": 6a x4, 6b0 and 6b3 FAIL.
   - Mutation "accept any value": 6c x7 FAIL, and 6d FAILs with rc 18.
   - Mutation "matrix on keeps none": 6b1 and 6b3 FAIL.
   - 6e alone is weak: it passed under the accept-any mutation because 6d died 18 at check_verify_all before mkdir. The pair 6d/6e still catches that mutation.
   - Note: 6a fails closed (empty output means FAIL) when it is run within 900 s of a real launch.
6. **Smoke evidence: CONFIRMED.**
   - The R0 server.log:279 shows `chat template, thinking = 1`, against `= 0` in M2 server.log:280.
   - resp1.json: finish=stop, reasoning_content is 373 chars, and content is clean code only.
   - aider: 1 case, `Applied edit to affine_cipher.py`, 16 passed, well-formed 100%, 0 malformed, completion_tokens 5953, 171.8 s, `--threads 1` (M2 used 4).
   - Caveat: R0 invariants.txt:20 holds `props_check=INVARIANT_MISMATCH n_ctx=49152!=196608` because wait_fn was first called with the total ctx. Line 22 is OK after the re-call. Annotate this in the run record.
7. **False PASS / effect on off runs:** Off runs are unaffected (claim 1). I found no path in the change that mislabels a run. See H1 and the judgement below.

## Findings (medium+)

- **H1 HARDENING (medium)**, wait_fn.sh:64-75 (unchanged) with R0 props.json.
  - wait_fn's props check does not cover reasoning.
  - /props reports `reasoning_format: none` even under the deepseek launch (R0 props.json default_generation_settings.params), so props cannot serve as proof.
  - The only runtime proofs are cmdline.txt and server.log `thinking = 1`.
  - Fix: the arm's acceptance should require `grep 'chat template, thinking = 1' server.log` plus one probe with non-empty reasoning_content before aider starts.
  - Not a defect: the cmdline comes from /proc and matches the recorded field.

No DEFECT found.

## Judgement: timeout risk for the 60-exercise arm

- **Prompt difference.** With thinking on, the template injects `Reasoning effort is set to xhigh ...` (R0 server.log:263, absent in M2) because aider sends no reasoning_effort. The arm therefore runs at the template's maximum effort, which is a prompt difference beyond the flags. Record it, or decide on an effort level deliberately.
- **Unbounded generation.** Matrix mode has no `-n` cap (n_predict -1) and uses greedy temp 0, so a looping think runs until n_ctx_slot 49152 unless the server cancels on client disconnect. Aider (litellm) retries timeouts, so an abandoned generation may keep a slot busy while the retry competes with it.
- **What to record:**
  - per request: wall time, completion tokens, reasoning_content length, finish_reason
  - per exercise: the count of 600 s timeouts and retries, from run.log `Timeout`/litellm lines
  - server.log task cancel/release lines after each timeout, to confirm the slot was freed
  - error_outputs and exhausted_context_windows
- **Stop rule:**
  - Abort and label the run INVALID-TIMEOUT, not scored, if any of the first 8 exercises has a timeout, or if more than 5% of requests time out cumulatively.
  - Separately, report pass rates only over exercises with zero timeouts, alongside the count of excluded exercises.
  - Never report pass_rate_1/2 alone if any timeout occurred.
  - Consider `-n` around 10000 at the server, so that runaway thinking ends as finish_reason=length (visible and countable) rather than as a silent client timeout.

VERDICT: CLEAN
