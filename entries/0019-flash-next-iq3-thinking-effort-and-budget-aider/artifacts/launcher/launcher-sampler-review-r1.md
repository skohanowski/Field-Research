# Launcher sampler/thinking change: adversarial review, round 1 (read-only, 2026-12-01)

Reviewer: Opus sub-agent, one bounded round. No GPU used, nothing sent to 8400/8401, no tracked file edited.
All launcher runs were on scratch copies in a `mktemp -d` dir (MX rewritten to the scratch dir, read_markers limited to a scratch LAST_START=1000, PATH shim so that `pgrep -x llama-server` returns 1); that dir was removed by its exact path.
Incident notes: (a) running the scratch copies of tests/test_launcher_count.sh also ran its existing read-only `sudo -n ss -tnpH` probe (rc 0). (b) two stderr capture files (e1.txt, e2.txt) were briefly written in <home> during the `--help` parse check and removed by exact name; neither existed before.

## Claims

1. **CONFIRMED.** Nothing set gives byte-identical output in all 12 modes. I patched the scratch copy of the OLD launcher to print its own two invariants echo lines (pre-sampler lines 199-200) in --dry-run. Then I diffed the full dry-run output of old against new for SAMPLING matrix/service x KV_UNIFIED 0/1 x REASONING unset/off/on. Result: 12/12 identical (launch line plus both header lines), 0 differences.
2. **CONFIRMED.** Exact argv for the combined case (REASONING=on, effort medium, temp 1.0, top-p 0.95, top-k 20, min-p 0), from start_fn_vulkan.sh:212-234:
   `... --jinja --reasoning on --reasoning-budget -1 --chat-template-kwargs {"reasoning_effort":"medium"} --reasoning-format deepseek --temp 1.0 --top-p 0.95 --top-k 20 --min-p 0 -lv 4`
   - The JSON survives as a single argv element. A message with spaces stays one element (`<Wrap up now.>`).
   - With all 12 variables set, each flag appears exactly once (temp, top-p, top-k, min-p, reasoning-budget, chat-template-kwargs, reasoning-format, reasoning). SAMP_* never meets the service defaults because service is refused (:136), so nothing is duplicated.
   - Every spelling matches b12191 `--help`. llama-server b12191 accepted the whole argv plus `--help` with rc 0, and it rejected bad JSON with rc 1, which shows the args are parsed.
   - If a flag were given twice, arg.cpp handlers assign in order, so the last one wins. This does not arise here.
   - `--chat-template-kwargs` writes `default_template_kwargs["reasoning_effort"]` exactly as the native `--reasoning-effort` flag does (common/arg.cpp:3555 vs :3730), so the two are equivalent.
3. **CONFIRMED.** Bad values and combinations exit 2 before anything is created.
   - Rejected with rc 2 (non-dry, BUDGET_S=999999, so a value that got through would show up as rc 19): `1e3`, ` 1.0`, `1.0 `, `+1`, `0x10`, `NaN`, `inf`, `1,0`, 5000-char strings, effort `medium","x":"y`, effort with a trailing newline, message `a;rm -rf x`, `$(id)`, a message with an embedded or trailing newline, a 5000-char message, budget 1000000000, a message without a budget, a budget with REASONING=off, effort with REASONING=off, SAMP_TEMP with service.
   - No run folder was created and LAST_START was unchanged.
   - Accepted, and harmless: `SAMP_TOP_K=010` and `REASONING_BUDGET=0004` (llama parses them as decimal), and `2.0000000000000000001` (rounds to 2.0).
   - No injection is possible: the values travel as array elements and are never eval'd.
4. **CONFIRMED by reading.** The real launch writes its header with the same `inv_head_lines` (:268) that --dry-run prints (:252). EXTRA_ENV is a global set by check_extra (:194) before both paths. A real launch is UNVERIFIED (no GPU), but `cmdline.txt` (:296) also records the real argv.
5. **CONFIRMED non-vacuous.** I ran the full test on scratch copies with 7 mutations. The unmutated base had 0 FAIL.
   - SAMP_TOP_K emitted as --top-p: 3 FAIL.
   - JSON key misspelled `reasoning_efort`: 3 FAIL.
   - Message passed without its flag: 1 FAIL.
   - EXTRA_ENV dropped from the alias= line: 13 FAIL.
   - check_extra moved after the clock check: 51 FAIL.
   - --min-p given the SAMP_TOP_P value: 2 FAIL.
   - SAMP_DRY_ALLOWED_LEN dropped from the service-refusal list: 1 FAIL.
6. **CONFIRMED.** The settings file and aider's temperature handling.
   - model-settings-thinking.yml differs from the iq3 entry of model-settings-0016.yml only in `use_temperature: false`.
   - The entry name `openai/local-flash-next-iq3-vulkan` matches the `--model` in run_aider.sh:27 and in runR1's aider/command.txt.
   - The aider build context <aider-bench>/aider (0.86.3.dev, clean tree, Dockerfile `COPY . /aider`) omits the temperature kwarg when `use_temperature is False` (aider/models.py:997-1004). benchmark.py never sets a temperature.
   - The server then uses its launch-time values (server-schema.cpp:118).
   - That the image matches this tree is inferred, not inspected. Live proof would be the server log's per-request sampler line, or the slot params showing temp=SAMP_TEMP.
7. **No silent-ignore path in the launcher.** Every variable is applied in every mode where it is accepted. Notes follow.

## Findings (medium+ only)

- **HARDENING (medium), start_fn_vulkan.sh:110-147: misspelled variable names are silently ignored.**
  - A misspelled variable (e.g. `SAMP_TOPK=20`, `REASONING_EFFROT=low`) launches with the GGUF/default sampler and exit 0. It is visible only as an absence in invariants.txt.
  - Fix: in check_extra, refuse any env name matching `^(SAMP_|REASONING_)` that is not in EXTRA_VARS.
- **HARDENING (medium), not a launcher defect: unset SAMP_* do not fall back to the llama.cpp defaults.**
  - The GGUF carries `general.sampling.temp/top_k/top_p`. The last run's props show top_k=20, top_p=0.95, min_p=0.05 (default) with nothing set.
  - So a "SAMP_TEMP=1.0 only" arm actually runs with top_k 20, top_p 0.95 and min_p 0.05, and none of these appear in launch_env.
  - wait_fn.sh (outside the pinned scope) logs top_k/top_p but not min_p, presence or dry. It checks only temperature, against a caller-given EXPECT_TEMP. The caller must pass SAMP_TEMP or the run fails closed with exit 21.
  - Recommendation: the matrix should set all four core samplers explicitly per arm.
- **HARDENING (pre-existing):** the server inherits the caller's environment (:237), so `LLAMA_ARG_*` variables (e.g. LLAMA_ARG_MIN_P, LLAMA_ARG_CHAT_TEMPLATE_KWARGS) would apply unrecorded wherever no command-line flag overrides them.
- **HARDENING (low, noted):** REASONING_BUDGET_MSG with spaces makes the space-separated key=value header lines ambiguous to parse.

No DEFECT found.

VERDICT: CLEAN
