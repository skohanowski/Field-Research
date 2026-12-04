# Flash Next quant matrix and long-context acceptance: test plan

Written 2026-11-29 ~16:50 UTC [operational note removed] by a read-only planner; revised after review r1 (~17:20 UTC). Nothing was run. Abbreviations: FR = <field-research>; PW = <perf-work>; SF = PW/serving-flashnext; MX = PW/matrix-20261129 (new); ST = <state>; E00NN = FR/entries/00NN-*; V-ART = E0008/runs/2026-11-09-matrix-vulkan/artifacts. **[P]** marks my proposal (not repo procedure); **[O]** needs the owner.

**Scope.** This plan covers TESTS only. It ends by producing evidence and a recommended flag set, then hands back to the main session. [operational note removed]

## 0. Conditions found today (read these first)
- **Kernel 6.8.0-151** (`uname -r`, /proc/cmdline). The repo profile records 6.8.0-149 (FR/hardware/v620x2-vm.md:13; README.md:17), and E0008 ran on 149 (E0008/README.md:16). The amdgpu DKMS module still reports 7.1.9.31600000 (`modinfo`), Mesa 25.2.8 and libdrm 2.4.125 are unchanged (`dpkg-query`), and the Vulkan binary sha256 still starts `8f88bf1eb003` with source tree 6ef57cca, clean (matches E0008/procedure.md:39). amdgpu was loaded by hand with `modprobe` at 16:44:10 after installing linux-modules-extra-151 (ST/test-190k/RESULT.md "Driver fix").
- **Both guards fail closed right now on harmless lines.** `journalctl -k -b -n 40` holds 23 `amdgpu ...: ring <name> uses VM inv eng N` init lines from that modprobe. They match `amdgpu.*(ring|reset|lost)`, so start.sh exits 10 (SF/start.sh:105-107, 137-138). method/thermal_guard.sh:36 would trip the same way. The same regex also misses `device wedged` and `timeout` (BRIEF.md §6, from E0012 PLAN.md:22-24).
- GPU hangs on record: 2026-11-18 (E0011/README.md:47) and 2026-11-29 05:53 (ring comp_1.2.0, Vulkan1, device lost in `create_checkpoint` on a 70,570-token request; BRIEF.md §0). The cause of neither is established.
- **IQ3_XXS has no VRAM headroom.** The incumbent server's own log warns `failed to fit params to free device memory` (SF/run/server.log:27). Its logged buffers on Vulkan1 add up to about 31,146 MiB against 30,704 MiB (server.log:194, 219, 226, 230, 247).
[operational note removed]
- **A download is running.** `hf download` pid 8416 for UD-IQ2_XS was running at 17:15 UTC (ST/downloads/run.sh).
[operational note removed]

## 1. Procedure digest (repo rules for a matrix run)
- **Status of the method.** method/README.md:3 calls it "a description, not a binding protocol". The client, the publisher and the original guard are not in the repo, so the cells "cannot be repeated from this folder alone" (method/README.md:8). The as-run harness is PW/matrix-20261109 plus PW/bench/bench_conc.py.
- **An arm** is one server launch per configuration (method/README.md:28):
  1. Check the preconditions: no server running, a fresh run directory, the start-to-start gap, the guard.
  2. Launch, then poll `/health` every 10 s for up to 1200 s.
  3. Send one 16-token warm-up.
  4. Run the four timed cells.
  5. Run aider on the same instance.
  6. Stop the server.
- **Timed cells** (method/README.md:15-18, 26; run_cells.sh:7-10, 46). Each is one bench_conc.py call per seed, in the foreground with `timeout 580`, `--no-think`, prompts sized with `--tokenize-url`.
  - `single12k_cold`: seeds 0-2, `--conc 1 --max-tokens 600 --cold`.
  - `single12k_warm`: seeds 0-3; seed 0 primes the cache and is excluded.
  - `x4_cold`: seeds 0-2, `--conc 4 --max-tokens 400`.
  - `x4_warm`: seeds 0-3; seed 0 primes the cache and is excluded.
  - The guard runs before every seed. The as-run commands are V-ART/bench-commands.txt:2-15.
- **Aider** (method/README.md:19, 27; run_aider.sh): subset60, `--edit-format whole --tries 2 --threads 4`, 12 GB container, harness 5dc9490. The settings file pins temp 0, no repo map and no streaming.
- **Medians and validity** (method/README.md:29, 39, 51):
  - A warm row counts only if `cache_n` > 0.
  - Compare only runs with the same slots, context per slot and reasoning setting.
  - Compare aider scores only on exercises that every run finished.
  - A dead server or a hand stop is recorded `aborted`.
- **Gap and guard** (method/README.md:33-34):
  - Starts must be at least 900 s apart (start to start), tracked through a marker file. Idle time, temperature and clocks were not checked.
  - The guard aborts on a bad publisher, a margin under 15 C, MemAvailable under 6 GiB, or an amdgpu ring/reset/lost line in the last 40 kernel lines.
[operational note removed]
- **Write-up** (CONTRIBUTING.md):
  - Entry **0016**: the next free number (:7, :78).
  - Folder layout `entries/0016-<slug>/runs/<UTC start date>-<label>/` with run.md, environment.md, results.jsonl and artifacts/ (:27-35).
  - Capture the environment at run time with `tools/capture_environment.sh` (:79).
  - README shape: Takeaway with a Confidence line, Setup, Results, Sources (:9-10, :39-41).
  - Every figure names its source file (:11). Failed and aborted runs get rows (:12). Causes are given as counts (:13).
  - Memory in GiB with `_gib` keys (:15). Every results.jsonl line carries `"entry": "0016"` (:16).
  - `tools/index.py` and then `tools/check.py` must both exit 0 (:82). Scrub everything private (:17).
  - Add a FINDINGS.md line if the advice changes (:83).
- **Required metadata** (CONTRIBUTING.md:14):
  - hardware `v620x2-vm`, GPUs used, kernel 151, driver and Mesa, KVM;
  - engine commit 6ef57cca0890d25e883a918bfc047ce42743434f (b12191);
  - model revision 084c631ac221016019d6e0a863afe92d90edd3b0 and the sha256 of each shard (E0008 did not hash, E0008/README.md:27).

## 2. Arms
**Two command lines.** The 2026-11-09 Vulkan as-run cmdline (E0008/procedure.md:44-51, V-ART/cmdline.txt) differs from today's start.sh (SF/start.sh:79-82) in these flags. Every other flag is identical (start.sh:30-36).

| flag | E0008 as-run | start.sh |
|---|---|---|
| `--host` | 0.0.0.0 | localhost |
| `--alias` | local-flash-next-iq3-vulkan | local-qwen-3.8-flash-next-iq3-xxs |
| `--kv-unified` | absent: 4 slots × 49,152 | present: one 196,608 pool |
| `--reasoning-format` | none | deepseek |
| sampling | `--temp 0` | `--temp 0.7 --top-p 0.8 --top-k 20 --min-p 0.0 --presence-penalty 1.5` |
| `-n` | absent | 8192 |

**All test launches use `--host localhost --port 8401`.** [operational note removed] Against the E0008 cmdline this is a recorded deviation: host 0.0.0.0→localhost and port 8400→8401. Aider uses `--network host`, so it still reaches the server.

- **M launch, per arm (matrix).** The E0008 as-run cmdline with `-m`, `--alias local-flash-next-<quant>-vulkan`, `--host` and `--port` changed.
  - It follows method/README.md:39 and the owner's "same run configuration". The matrix sampling (temp 0, no presence penalty) also keeps aider unbiased.
  - A 49,152-token slot cannot hold 190k, so the M launch does not test long context.
- **S launch, per arm (service shape) [P].** The start.sh flags with the model, alias and port swapped, and `-c 229376` (= 56×4096: the owner's 228,000-token shape plus spare). Batch stays at `-b 4096 -ub 1024`.
- **L launch (256k) [P].** As S but `-c 262144` (= n_ctx_train, server.log:125). Run only when the main session names the quant and time remains (§6, tier 10).
- **IQ3 A0 [P].** The start.sh flags unchanged (196,608) except port 8401, launched with start_fn_vulkan.sh, not start.sh.

**Fit estimates.** Every quant carries the same 28,800,138,432-byte embedding-table shard (HF tree 084c631). On IQ3 it is mmapped to CPU_Mapped 27,466 MiB (server.log:196). I assume the same placement for the other quants (not verified; read the load lines). GPU weights split 1:1 against 30,704 MiB per card:

| quant | total | GPU part | per card | vs IQ3 per card |
|---|---|---|---|---|
| UD-IQ3_XXS (control) | 77.88 GiB | 51.06 GiB | logged 25,735 / 26,044 MiB | — |
| UD-IQ2_XS | 70.62 | 43.80 | ~22.4 GiB | −3.6 GiB |
| UD-Q2_K_XL | 74.12 | 47.30 | ~24.2 GiB | −1.9 GiB |
| UD-Q2_0 | 65.70 | 38.88 | ~19.9 GiB | −6.1 GiB |

- **KV at q8_0.** 1,530 MiB per card per 196,608 cells (server.log:218-231), about 7.97 KiB per token per card. That is +255 MiB at 229,376 and +510 MiB at 262,144.
- **Compute buffers grow with n_ctx_seq.** 988/1,202 MiB non-unified against 2,834/3,360 unified at 196,608 (BRIEF.md §2; server.log:246-247).
  - Extrapolated [estimate]: Vulkan1 ~3,840 MiB at 229,376 and ~4,320 MiB at 262,144.
  - Vulkan1 is already about 442 MiB over budget, so S needs about 1.2 GiB of savings per card and L about 1.9 GiB.
  - Expected outcome: IQ3 is over budget at S and L, Q2_K_XL fits S and is marginal at L, and IQ2_XS and Q2_0 fit both.
- **Host RAM.** Table page cache ~26.8 GiB, RSS 7.08 GiB (E0008/README.md:63), aider ≤ 12 GiB and Vulkan_Host 1.7 GiB. That is tight; E0008 ran with the same load.
- **Q2_0 risk.** Q2_0 may be a newer ggml type than b12191 supports. A load failure is a `failed` row, not a reason to rebuild.

**Fit verdict (fail closed) [P].** A launch that loads is NOT evidence of fit, because RADV spills to GTT instead of failing (the IQ3 incumbent over budget ran 5.4 days, BRIEF.md:8, 23). Per card, compute B = the sum of the logged Vulkan buffers (model + Vulkan KV lines + RS + compute) and G = the sampled peak of `mem_info_gtt_used` minus the reading taken before launch.
- **GTT limit L (review r2 D3).** L = 1,536 MiB + H, where H is the sum of every `Vulkan_Host ... buffer size = <x> MiB` line in THIS launch's own server.log (model, compute and output; on the incumbent these were 497.32 + 1,692.08 MiB plus an output buffer, SF/run/server.log:195, 248). Read H from the log; never hard-code it.
  - The log does not split H between the cards, so each card's G is tested against the full L, and also G0 + G1 ≤ 3,072 MiB + H.
  - The 1,536 MiB base sits above the 1.04 GiB that E0011's under-budget IQ3 base read (E0011/README.md:42).
- `fits`: B ≤ 30,704 MiB on both cards AND both GTT tests pass.
- `over VRAM (spills to GTT)`: B > 30,704 MiB on either card, or either GTT test fails.
- `fit UNVERIFIED`: any buffer line, any Vulkan_Host line or any GTT sample missing, unparseable or unreadable. That includes zero Vulkan_Host lines found. It is never reported as fitting.
- Also record whether the `failed to fit` warning appears.
- The fit verdict goes beside every §3 verdict. A configuration that is over VRAM is never reported as fitting, even if §3 passes.

**Scripts to write before running.** No existing launcher works as-is. Put them in **MX**. Their parameterised copies go to `entries/0016-*/artifacts/harness/` at write-up (CONTRIBUTING.md:35). Every script fails closed: a missing input or a non-zero rc from a sub-command is ABORT, never PASS.

1. **MX/start_fn_vulkan.sh.** Copied from PW/matrix-20261109/start_axs_vulkan.sh. Differences:
   - (a) The hard-coded `MODEL` (line 15), `CTX` (line 14) and alias (line 20) become required env MODEL_DIR, MODEL_FILE, ALIAS and CTX. New env:
     - KV_UNIFIED=0|1 (adds `--kv-unified` right after `-c`, as start.sh:79);
     - SAMPLING=matrix|service (matrix = `--reasoning-format none --temp 0`; service = start.sh:81 from `--reasoning-format deepseek` to `-n 8192`);
     - BATCH and UBATCH (default 4096/1024);
     - RUN_DIR. All are required or validated; anything else exits 2.
   - (b) `--host localhost --port 8401` are constants. A preflight aborts if anything listens on 8401 (`ss -ltn`).
   - (c) The guard is `MX/guard_fn.sh --since-baseline`, replacing `$R/vllm/guard.sh` (line 51); see the baseline under script 3.
     - invariants.txt records the baseline file contents (boot_id and epoch).
     - It also records the two known-benign lines that come before the baseline, with their journald stamps: `amdgpu 0000:01:00.0: kiq ring mec 2 pipe 1 q 0` (1795970649.778515) and `amdgpu 0000:02:00.0: kiq ring mec 2 pipe 1 q 0` (1795970650.266500).
   - (d) The gap check reads these markers: PW/arms/LAST_START, PW/flashnext/LAST_START_C2, PW/matrix-20261109/LAST_START, PW/results/contention-20261119/LAST_START, SF/run/LAST_START and MX/LAST_START. It writes only MX/LAST_START.
   - (e) invariants.txt adds: all shards with size and the sha256 copied from VERIFY.md (§6 P0), the full env, and the VRAM/GTT sysfs baseline per card (`mem_info_vram_used` and `mem_info_gtt_used`).
   - (f) It starts MX/sampler_fn.sh instead of monitor_c3.sh (line 75).
   - (g) It writes launch_epoch.txt (`date +%s.%N`) before launching. Everything else is unchanged.
2. **MX/wait_fn.sh.** Copied from PW/matrix-20261109/wait_arm_vulkan.sh. Differences:
   - Arguments RUN_DIR, EXPECT_NCTX_SLOT, EXPECT_SLOTS, EXPECT_ALIAS, EXPECT_TEMP replace the ARM case (line 8) and the constants 49152, 4 and 0 (lines 46-49). The caller passes them from the launch config, never from what it observes. For a unified launch EXPECT_NCTX_SLOT = CTX; for M it is 49152.
   - Port 8401.
   - The removed kernel check (line 22) is restored as `MX/guard_fn.sh --since <launch_epoch>`; a hit exits 18.
3. **MX/guard_fn.sh.** Copied from FR/method/thermal_guard.sh. Differences:
   - The kernel check (lines 34-36) is replaced. Read `journalctl -k -b -o short-unix --no-pager --since @<E>` and pipe it to a verbatim copy MX/kev.py (from PW/results/contention-20261119/kev.py) in `jevents` mode. There are two modes:
     - `--since <launch_epoch>`: E = launch_epoch − 30.
     - `--since-baseline`: E = the epoch in MX/guard_baseline.txt. There is no `--since-boot` mode.
   - **Baseline (review r2 D1).** Without a baseline the guard ABORTs today: the 16:44 hand driver load left two `kiq ring mec 2 pipe 1 q 0` lines that match OLD and not BENIGN (checked: kev.py jevents prints exactly these two lines for this boot).
     - In P0, the operator derives the baseline once: E_base = ceil(the journald stamp of the last amdgpu driver-init line of the current boot) + 1 s. That line is found with `journalctl -k -b -o short-unix | grep -i amdgpu | grep -E 'Initialized amdgpu|Cannot find any crtc' | tail -1`; today it is 1795970650.509508, so E_base = 1795970652 (16:44:12 UTC).
     - Write `boot_id=<cat /proc/sys/kernel/random/boot_id> epoch=<E_base> derived_from=<that line>` to MX/guard_baseline.txt.
     - guard_fn ABORTs if the file is missing or malformed, or if its boot_id ≠ the current boot_id.
     - If the host is rebooted later, the baseline becomes that boot's start, with the same derivation re-done on the new boot (the driver then loads at boot time). The new boot_id is written by the operator and recorded in the run notes.
     - BENIGN is never widened, and no line is ignored, to make the kiq lines pass. They are excluded only because they come before the baseline.
   - Its rule (kev.py:18-20): a line is an event if it does NOT match BENIGN `uses vm inv eng` and matches OLD `amdgpu.*(ring|reset|lost)` OR NEW (wedged, timedout, job timeout, page fault, protection fault, gpu hang, device lost, lost from bus, gpu is lost, `ring \S+ timeout`, `timeout, signaled`, `*error*`). Case-insensitive.
   - Uses journald real-time stamps, not `dmesg -T`: the dmesg clock lags by about 15 s (kev.py:4-6).
   - ABORT on any of: journalctl rc ≠ 0; a bad or stale baseline file; kev.py rc ≠ 0; grep rc ≥ 2; any event line printed.
   - Publisher, margin and memory checks are unchanged. THERMAL_URL defaults to localhost:9310/temps.
4. **MX/sampler_fn.sh.** Copied from E0011 artifacts/sidecar-test/harness/sampler.sh. Differences:
   - Every 30 s, sample per card `mem_info_vram_used` and `mem_info_gtt_used`, `/health` on 8401, and `guard_fn.sh --since <launch_epoch>` (its event lines go to kernel_events.txt), replacing the dmesg SVM block (lines 10-13).
   - **Peers (review r2 D4).** It also logs `sudo -n ss -tnpH state established '( sport = :8401 )'`, once per 30 s sample, with the pid of each peer.
     - Without sudo, ss shows no process for aider's root-owned container sockets (run_aider.sh:28 has no `--user`).
     - A peer is attributed only if its pid is a harness pid (recorded in MX run notes), or if `/proc/<pid>/cgroup` contains the aider container's full id. That id is recorded at aider start with `docker ps --no-trunc -q --filter ancestor=aider-benchmark`.
     - If sudo is refused, a pid has no process, or the container id cannot be recorded, write `peer_check=UNVERIFIED` for that sample.
   - It stops when the pid is gone or the file `stopping` exists.
5. **MX/cells_fn.sh.** Copied from FR/method/run_cells.sh. Differences:
   - BASE_URL defaults to http://localhost:8401 and THERMAL_GUARD to `MX/guard_fn.sh --since <launch_epoch>`.
   - **Warm-up fix:** write warmup.done only if curl rc = 0, the HTTP code is 200, and `choices[0].message` has non-empty content or reasoning_content (checked with `python3 -I`). Otherwise exit 27 and write nothing. This replaces lines 35-38, which mark the warm-up done whatever the result.
   - It appends one line per completion request it sends to `sent_requests.log` (seed and stream count).
6. **MX/long_ctx_probe.py** (new, stdlib only). Implements §3 and has modes `single` and `shape`.
   - Filler: the source files of PW/llama.cpp-vulkan at 6ef57cca, sorted by path, with their sha256 recorded.
   - Size each prompt with `/tokenize`, plant the needles, and write expected.json before sending.
   - Stream to localhost:8401 and save every request body.
   - Exit 0 PASS, 1 FAIL, 3 UNVERIFIED (timeout or missing evidence).
7. **MX/model-settings-0016.yml.** One entry per alias, copied from the `openai/local-flash-next-iq3-vulkan` entry of PW/matrix-20261109/model-settings-vulkan.yml:31.
   - Aider runs through FR/method/run_aider.sh with `PORT=8401 BASE_HOST=localhost SETTINGS_FILE=MX/model-settings-0016.yml MODEL_ID=<alias>`. run_arm_vulkan.sh is not used because its settings path is hard-coded (line 11).
8. **MX/count_requests.sh.** Counts the completion requests the server received in a window. It counts `new prompt` lines in server.log (format at SF/run/server.log:304) between two line offsets.
   - Self-test after the warm-up: the count must be exactly 1, else abort.
   - It compares against the harness count. Timed cells and probes use sent_requests.log. During aider no exact count exists, so the check is that every peer logged by sampler_fn.sh is the aider container or the harness.
   - A mismatch or an unknown peer marks the run **contaminated, UNVERIFIED**.
   - Any `peer_check=UNVERIFIED` sample makes that run's contamination check UNVERIFIED, never passed, and the write-up says so.

## 3. Long-context acceptance (S launch; fails closed)
**Prompt [P].**
- Size the prompt to **189,000 ±1,000** tokens with `/tokenize`.
- Plant three needles at 2 %, 50 % and 97 % depth: "The access code for vault <NAME> is <8 digits>". Names and codes come from a seed and go to expected.json before sending.
- The final question asks for JSON {name: code}.
- Request body: `temperature 0`, **`presence_penalty 0`**, max_tokens 256, reasoning off, stream on. The presence penalty is set explicitly because S, L, A0, batch and verification launches launch with the service default `--presence-penalty 1.5` (owner-approved 2026-11-23, SF/start.sh:23-26, 81). Unset fields keep that default (start.sh:26), and a 1.5 penalty works against the repeated tokens the answer needs.
- **Client timeout 7,200 s** at ~190k and **10,800 s** at ~255k. The estimated 190k prefill is 33-56 min (fit to BRIEF.md:29 data, review r1 F5).
- A client timeout is **UNVERIFIED-timeout**, recorded apart from FAIL and never read as a context failure.

**PASS requires every item below; any missing or unreadable item → UNVERIFIED.**
- HTTP 200 and `finish_reason` stop.
- `usage.prompt_tokens` ≥ 185,000 and ≤ 192,500.
- 3/3 codes exact.
- `guard_fn.sh --since <launch_epoch>` clean.
- No `DeviceLost|ErrorDeviceLost|terminate called` in server.log.
- The pid is alive, `/health` returns 200 afterwards, and a 16-token follow-up answers.
- count_requests.sh matches.
- Record TTFT, prefill t/s (server `timings`), decode t/s and the fit verdict (§2).

**Capacity shape (same launch).**
- Four concurrent requests, each with three needles of its own: two of 89,000 prompt tokens + max_tokens 1,000, and two of 23,000 + 1,000. The 24k pair starts 30 s after the first pair.
- 228,000 tokens against `-c 229376`, within n_ctx_train 262,144.
- Each request: temperature 0, presence_penalty 0, and **`id_slot` = i** (session i = 0..3: the two 90k sessions are 0 and 1, the two 24k sessions 2 and 3). Timeout 7,200 s.
- Record per stream: TTFT, decode t/s, the longest gap between chunks while another stream is prefilling, and the wall time.

**Capacity criterion (answers the owner's question b; replaces the first-token-before-earliest-end rule).** Review r3 showed that rule fails genuinely concurrent runs, because the server prefills slots in interleaved batches: a 24k answer can end before a 90k stream's first token. The criterion below rests on these mechanics of this build (6ef57cca; source PW/llama.cpp-vulkan/tools/server/server-context.cpp):
- **Slots.** A request's `id_slot` picks that slot (server-context.cpp:5398 reads it; 1806-1815 honour it and log `selected slot by id (N)`). Without it, a real client lands on the slot whose cached prefix matches best (LCP similarity, threshold 0.1, common/common.h:713, logged `selected slot by LCP similarity`). So a client's next turn reuses its own slot's KV only while that KV is still in the pool.
- **Idle slots keep their KV.** `--no-cache-idle-slots` turns off the save-to-RAM-and-clear step for idle slots on a new task. That step is `[TAG_IDLE_SLOT_CLEAR]` at server-context.cpp:3082-3095; help text: "save idle slots to the prompt cache on new task, and clear them when using unified KV". `-cram 0` disables the RAM prompt cache (help: "0 - disable"; server-context.cpp:1597-1605).
- **Eviction is logged.** An idle slot loses its KV only when a decode cannot find room. The server then calls `try_clear_idle_slots()` (server-context.cpp:4763), which logs `purging slot N with M tokens` (server-context.cpp:1914-1937), and then `failed to find free space in the KV cache` (:4766). There is no RAM copy, so a purged session re-prefills its whole context on its next turn.
- **Service relevance.** Real agent sessions depend on this idle-slot KV retention, because their next turn is a long cached prefix. A configuration that purges under the 2×90k + 2×24k load is itself a service-design finding: an evicted 90k session costs a full re-prefill of minutes.
- **Fields in this build:**
  - `GET /slots`, per slot: `id`, `n_ctx`, `is_processing`, `id_task`, `n_prompt_tokens` (= tokens held in the slot), `n_prompt_tokens_processed` and `n_prompt_tokens_cache` (server-context.cpp:815-827).
  - Per response: `timings.cache_n` and `timings.prompt_n` (server-common.cpp:143-145), and `usage.prompt_tokens_details.cached_tokens` (server-task.cpp:362).
  - The old server log has 0 `purging slot` lines (grep of SF/run/server.log*).

**Conditions, all evaluated fail closed:**
- **C1, concurrent submission (necessary, not sufficient):** all four first-turn requests were sent before the earliest first-turn end. The client's monotonic send and end stamps are recorded.
- **C2, simultaneous service:** `/slots` is polled every 5 s from the first send to the last end. At least one poll shows all four slots `is_processing: true` at once. Rationale: the 24k pair is sent 30 s after the 90k pair and the 90k prefills take minutes, so a concurrent server holds four busy slots for minutes, and a serial one never does.
- **C3, co-residence:** one `/slots` read after all four first turns end and before any follow-up. For every slot i, `is_processing` is false and `n_prompt_tokens` ≥ session i's `usage.prompt_tokens`, and the sum over the four slots is ≥ 224,000. That puts all four contexts in the 229,376-cell pool at the same moment.
- **C4, the KV is real and reusable:** then, one session at a time, a follow-up turn on each session. The body is the original messages + the exact assistant content returned + the user message "Repeat the three access codes as JSON.", with the same `id_slot` = i, temperature 0, presence_penalty 0, max_tokens 64, `cache_prompt` true, stream on, and a 900 s timeout.
  - `timings.cache_n` ≥ 0.99 × the first turn's `usage.prompt_tokens`. The 1 % allows for re-rendering the assistant turn of the template.
  - `usage.prompt_tokens_details.cached_tokens` equals `timings.cache_n`.
  - `timings.prompt_n` ≤ 0.02 × the first turn's prompt_tokens + 200.
  - The same 3 codes are returned.
- **C5, no eviction:** the shape window of server.log (from the first send to the last follow-up end) has 0 lines matching `purging slot` or `failed to find free space in the KV cache`, and exactly 8 `selected slot by id (` lines, whose ids are {0, 1, 2, 3} each twice.
- Pool check: the follow-ups add about 4 × (20 + 64) tokens beyond the first turns' prompts and outputs. The answers are about 50-token JSON, so this stays within 229,376.

**Verdict:**
- **PASS:** every first-turn PASS item of §3 (12/12 needles, HTTP 200, guard and log checks) AND C1-C5 for all four sessions.
- **FAIL** (all the fields involved present and parsed):
  - any first-turn FAIL;
  - C2: no poll shows four busy slots, i.e. serial service;
  - C3: a slot holds fewer tokens than its prompt, i.e. a context dropped;
  - C4: cache_n below the bound, i.e. re-prefilled, or wrong codes;
  - C5: any purge or free-space line, or a 4xx/5xx such as context exceeded.
  - Report which condition failed. A C3/C4/C5 failure is reported as "contexts not retained (eviction)".
- **UNVERIFIED:** any needed field, poll or log window is missing or unparseable; `/slots` is unavailable; the `selected slot by id` lines do not match; a timeout; or C1 cannot be computed. Never PASS.

**Time cost per shape run:** about 2-3 min (polls are free; four follow-ups at a few hundred tokens of prefill + ≤ 64 tokens of decode each, plus one `/slots` read). If a session was purged, its follow-up re-prefills about 89k tokens (up to the 900 s cap) and FAILs C4 anyway. Budgets in §6 are unchanged (inside the 2.5 h S budget).

**Implementer delta for MX/long_ctx_probe.py (mode `shape`):**
- **Remove `check_overlap()`** (long_ctx_probe.py:390-401). Add:
  - `send_shape(args)`: adds `"id_slot": i` to each first-turn body and records `t_send`, `t_first` and `t_end` (monotonic), the full response, and the assistant content per session.
  - `poll_slots(base, stop_event, out)`: a thread doing `GET {base}/slots` every 5 s with a 10 s timeout. Each JSON array goes to `slots_poll.jsonl` with a stamp. A failed poll is recorded as an error row.
  - `check_c1(resps)`: `max(t_send) < min(t_end)`.
  - `check_c2(polls)`: any poll where `len(rows)==4 and all(r["is_processing"] is True)`; no valid poll → UNVERIFIED.
  - `check_c3(slots_after, resps)`: map by `id`; check `n_prompt_tokens` against `resps[i]["usage"]["prompt_tokens"]` and the sum ≥ 224000; a missing key → UNVERIFIED.
  - `follow_up(base, i, first_body, assistant_text)`: sequential, as in C4.
  - `check_c4(fu, first)`: the bounds above, reading `fu["timings"]["cache_n"]`, `fu["timings"]["prompt_n"]` and `fu["usage"]["prompt_tokens_details"]["cached_tokens"]`, plus the codes. In stream mode, take timings and usage from the final chunk.
  - `check_c5(server_log, off_start, off_end)`: regexes `purging slot`, `failed to find free space in the KV cache` and `selected slot by id \((\d)\)`.
- **Combine:** FAIL if any condition is FAIL, else UNVERIFIED if any is UNVERIFIED, else PASS. Exit codes as before (0/1/3).
- `count_requests.sh` expects 8 completion requests for a shape run (4 + 4), plus the warm-up and the 16-token follow-up.

**256k step (L launch).**
- One probe of 255,000 ±1,000 prompt tokens, timeout 10,800 s, PASS with prompt_tokens ≥ 250,000.
- Then the capacity shape again.

## 4. Accuracy ("still accurate enough to be useful")
- **What the repo uses.** Only the aider subset60 (method/README.md:19; E0008/README.md:50-53; E0009), about 90 min per run (5,373 s, V-ART run.md). Two runs of the same configuration differed by 6 passes (E0009/README.md:78).
- **Proposal [P].** The aider cell of each M launch is compared with the same-day IQ3 control on the shared finished exercises (E0009/artifacts/compare_aider.py, McNemar), along with the malformed count. The needle results of §3 are the long-context check.
- **Gate [O], default:** a quant passes if all of these hold:
  - pass@2 ≥ control − 6;
  - malformed ≤ control + 3;
  - 3/3 needles and 12/12 in the capacity shape.
  - The verdict means "no loss detected beyond the noise". The owner makes the final call.

## 5. Batch-size arm [P]
- **What E0012 measured.** 27B, HIP, one GPU, MTP 3, control `-b 2048 -ub 512` (not 4096/1024). The neighbour stream ran 0.50/0.54 t/s at the control, 1.83 at `-b 512` and 3.29/3.26 at `-b 256 -ub 256`. The cost was 12k first token +0.1 %/+7.3 % and long-prompt first token +5.8 %/+19.6 % (E0012/README.md:11, 46-49).
  - FINDINGS.md:12 advises a smaller `-b` for that setup.
  - Flash Next Vulkan at 4096/1024 measured 0.225/0.216 t/s (E0011/README.md:41).
- **Test (review r2 D2).** The batch arm carries its own 4096/1024 control on the same quant and the same `-c` the main session names.
  - **Control launch** (`-b 4096 -ub 1024`): `interference_2x40k` and `single12k_cold` only. The capacity-shape control is that quant's S run from the same night, which is at 4096/1024.
  - **Point launch** (`-b 512 -ub 512`): `interference_2x40k`, `single12k_cold` and the capacity shape.
  - `-b 256 -ub 256` is tier 10.
  - Cells:
    - `interference_2x40k`: `--prompt-tokens 40000 --conc 2 --runs 1 --max-tokens 1500 --cold --stagger-on-first-token`, seeds 0 and 1 (E0011 cells.sh:30), on 8401, timeout 580;
    - `single12k_cold`: 3 seeds.
- **Recommendation rule [O], default:** pick the setting with the highest neighbour rate whose capacity-shape wall time is ≤ 1.25× the control's and whose 12k first token is ≤ 1.15× the control's.
  - The verdict is **UNVERIFIED** unless both control cells ran the same day on the same quant at 4096/1024. Otherwise the figures are reported as measurements only.
  - Log the compute buffer at each `-ub`.

## 6. Order, time, stops
- **P0 gate, before ANY run:** no `hf download` process (`pgrep -f 'hf download'` empty) AND ST/downloads/VERIFY.md shows every shard of all four quants matching the sha256 in tree 084c631. If IQ3 shards are missing from it, hash them in P0. Nothing starts before that, R1 included.
- **Launch spacing.** Each launch is ≥ 900 s after the previous start. [P] Add 10 min idle with the guard margin ≥ 15 C before each launch. Allow 15 min for a cold-cache load.
- **Every arm ends the same way.** After aider (M) or the last request (S/L/B), and BEFORE stopping the server, run `guard_fn.sh --since <launch_epoch>`, read sampler_fn's kernel_events.txt, and run count_requests.sh.
  - A kernel event marks that arm `aborted` (all its rows) and stops the sequence.
  - A count mismatch marks it contaminated/UNVERIFIED.

[operational note removed]
- **Start rule, checked by the operator before each run (fail closed: an unreadable clock or a missing budget means do not start):** start a run only if `now + upper budget + 15 min ≤ 13:30 UTC Monday`.
- **Caps inside a run.** Each aider cap is min(3 h, 13:30 UTC − now − 20 min). Each probe's client timeout is also cut to end by 13:30 UTC; a probe cut short this way is UNVERIFIED-timeout.
- **13:30 UTC:** stop any run in progress and record it `aborted: test window ended`.
- **By 14:00 UTC:** every test server is stopped and the GPUs are idle (publisher `busy_pct` 0, power < 50 W on both cards), and this is recorded.
- **Earliest start:** when P0 passes and the plan and scripts have cleared review. That leaves about **17-18 h of GPU time**.
  - Downloads run one after another: IQ2_XS done ~17:10 UTC, Q2_K_XL ~17:45, Q2_0 ~18:15, hashes after; P0 is estimated ~19:00 UTC Sunday.
  - **Q2_0 will most likely get no runs tonight** (runs 8-9 are below the cut line).

**Budgets.** Each launch carries about 30 min of overhead (10 min idle, ≤ 15 min load, 5 min end-of-arm checks). Estimates per run type:
- 190k probe: 33-56 min.
- 255k probe: 58-100 min (review r1 F5).
- Capacity shape: 35-60 min.
- Matrix cells: 25 min, and aider 90 min (V-ART run.md).
- Batch cells: interference_2x40k ~15 min, single12k_cold ~8 min.
- Upper budgets: A0 1.5 h, S 2.5 h, M 2.5 h, batch arm (control launch 1 h + point launch 2 h) 3 h, L 3.25 h.

**Priority list and cut line** (run in this order; the clock times assume a 19:00 UTC start at upper budgets):

| # | tier | run | contents | budget | ends by |
|---|---|---|---|---|---|
| P0 | gate | — | downloads done, VERIFY.md all matched, capture_environment, MX/guard_baseline.txt derived and recorded, guard_fn `--since-baseline` clean, no llama-server, 8401 free, publisher ok | before 19:00 | — |
| 1 | MUST | IQ3 A0 | service flags at 196,608: the 190k probe (the owner's question about the incumbent) | 1.5 h | 20:30 |
| 2 | MUST | IQ2_XS S | -c 229376: 190k probe + 2×90k+2×24k shape | 2.5 h | 23:00 |
| 3 | MUST | Q2_K_XL S | same | 2.5 h | 01:30 |
| 4 | MUST | IQ3 M | matrix cells + aider: the same-day control | 2.5 h | 04:00 |
| 5 | MUST | IQ2_XS M | matrix cells + aider | 2.5 h | 06:30 |
| 6 | MUST | Q2_K_XL M | matrix cells + aider | 2.5 h | 09:00 |
| — | — | **cut line: everything below is dropped first, from the bottom up** | | | |
| 7 | if time | batch arm: 4096/1024 control launch + `-b 512 -ub 512` point launch | on the quant the main session names after run 6 (hand-back); §5 | 3 h | 12:00 |
| 8 | if time | Q2_0 S | 190k probe + shape (the owner listed Q2_0 for comparison only) | 2.5 h | fails the start rule at upper budgets (12:00 + 2.5 h + 15 min > 13:30) |
| 9 | if time | Q2_0 M | matrix cells + aider | 2.5 h | — |
| 10 | dropped unless runs finish early | L 262144, batch `-b 256 -ub 256`, IQ3 S at 229,376, R12 verification of the recommended flags | | 1.75-3.25 h each | — |

- **Totals.** MUST runs (1-6) total 14 h; runs 1-7 total 17 h; runs 1-8 would total 19.5 h. At upper budgets runs 8, 9 and tier 10 are expected NOT RUN. They run only if earlier runs finish well under budget and the start rule passes.
- **If the start slips,** drop from the bottom of the list. Never drop run 4 (the IQ3 control) while a Q2 M arm is kept, because without it no Q2 aider score can be judged.
- **Hand-back after run 6:** the main session names the quant for run 7 and decides what fills any remaining time.
- **Anything not run** is listed in Results and results.jsonl as `not-run: test window ended [operational note removed]` (CONTRIBUTING.md:12). Nothing about it is inferred. Write "not run" and give no estimate in its place; in particular, IQ3 at 229,376 and the 256k step stay not run.
- **Out of scope:** the plan ends with the evidence and the recommended flags. [operational note removed]
- **Guard trip or GPU hang (review r2 H1, main-session ruling).** Run 1 stays first because it answers the owner's primary question. On any guard trip the operator:
  - stops that arm and saves the evidence (below);
  - starts nothing further;
  - reports to the main session, which decides what happens next.
  - Results of any arm run after a hang on the same boot are flagged `after a GPU hang on this boot` in run.md, results.jsonl notes and the README.
- **Hang or device loss.** Stop at once.
  - Within 5 min, copy `/sys/class/drm/card*/device/devcoredump/data` if present (sudo -n), plus the journal, the server.log tail and the client rows.
  - Mark the arm `aborted` (CONTRIBUTING.md:12-13) and the configuration a serving FAIL.
  - No restart and no reboot without the owner. The repo has no reboot rule; E0011's harness also stopped its sequence after the device loss.
- **Hard stops:**
  - a P0 failure, or a guard failure;
  - margin < 15 C, or MemAvailable < 6 GiB;
  - a sha256 mismatch;
  - a launch not healthy at 1,200 s (record failed, continue to the next arm);
  - aider over 3 h (record aborted, continue);
  - any kernel event;
  - a permission refusal;
  - missing evidence (UNVERIFIED);
  - [operational note removed]

## 7. Open questions for the owner (default in brackets)
1. Accuracy gate [§4 default].
2. Batch recommendation rule [§5 default].
3. Reboot after a GPU hang [no; stop and report].
4. Q2_0 fails to load on b12191: rebuild? [no; record failed].
5. amdgpu `lockup_timeout` [leave unset during the matrix].
6. Is a synthetic code-plus-needle 190k prompt acceptable as the "real request" proof? [yes].
7. Add a dated kernel-151 line to hardware/v620x2-vm.md? [yes].
8. `--host`: the matrix arms deviate from E0008's 0.0.0.0 to localhost (and 8401). Acceptable for comparability? [yes; recorded deviation, no effect on measurements expected].

## Out of scope, reported to main session
- SF/start.sh:105-107 and method/thermal_guard.sh:36 trip on benign `uses VM inv eng` lines. Their last-40-lines window can also scroll a hang out of view. Fixing start.sh is the owner's call; the test scripts use guard_fn.sh instead.
- method/run_cells.sh:35-38 writes warmup.done whether or not the warm-up succeeded. MX/cells_fn.sh does not inherit this: warmup.done only after HTTP 200 with non-empty content, else exit 27 (§2 item 5).
- SF/start.sh:68 GAP_MARKERS does not read MX/LAST_START, so a later start.sh run could ignore the 900 s gap after a test launch.

## Review r1 dispositions
| finding | disposition | where |
|---|---|---|
| F1 [operational note removed] | applied: all test launches on localhost:8401; count_requests.sh fail-closed check | §0, §2 (host/port, scripts 1, 4, 8), §3, §6 |
| F2 guard pattern | applied: kev.py:18-20 rule, journald stamps, errors → ABORT | §2 script 3 |
| F3 no kernel check over aider/arm end | applied: end-of-arm guard + 30 s sampler | §2 script 4, §6 |
| F4 download overlap | applied: P0 gate before any run; "arrival order" line removed | §6 |
| F5 probe timeouts | applied: 7,200/10,800 s, timeout = UNVERIFIED; budgets redone | §3, §6 |
| F6 presence penalty | applied: explicit 0, source cited | §3 |
| F7 fit false PASS | applied: buffer sum + GTT thresholds, fail closed | §2 fit verdict |
| F8 [operational note removed] | applied: hand-back after run 6 | §5, §6 |
| F9-F13 | rejected: low severity (floor is medium). F9 is moot because run 1 (A0) now uses start_fn on 8401 | — |
| H1 `--host` | applied through F1; listed as Q8 | §2, §7 |
| H2-H9 | rejected: hardening/low. H4's warm-up part is covered by the out-of-scope item | — |
| **r2** D1 `--since-boot` guard trips on the kiq init lines | applied: `--since-baseline` with E_base = 1795970652 derived from the journal (the reviewer's example 1795971900 is 17:05 UTC, not 16:45; the derivation is used instead); boot_id assert; reboot rule; kiq lines recorded in invariants.txt; BENIGN not widened | §2 scripts 1(c), 3; §6 P0 |
| r2 D2 batch arm has no control | applied: a 4096/1024 control launch inside the batch arm; verdict UNVERIFIED without it; budget 3 h | §5, §6 |
| r2 D3 GTT limit | applied: L = 1,536 MiB + H read from this launch's own log; unparseable → UNVERIFIED | §2 fit verdict |
| r2 D4 aider peer attribution | applied: `sudo -n ss -tnpH` + cgroup match on the container id; unresolved → UNVERIFIED | §2 scripts 4, 8 |
| r2 H1 run order | not reordered (main session); added a guard-trip handling rule and the post-hang flag | §6 |
| r2 L1 time sum | applied: totals corrected (14 / 17 / 19.5 h) | §6 |
| r2 L2-L6 | rejected: low severity (floor is medium). L2's download timing is now stated in §6 per the main session | — |
| [operational note removed] | applied: [operational note removed] | §6 |
| Capacity criterion (main-session design question, after scripts review r3 finding 2) | applied: the first-token-before-earliest-end rule is replaced by C1-C5 (send overlap, four busy slots in /slots, co-residence, follow-up cache reuse, no purge lines), verified against the server source of build 6ef57cca | §3 capacity criterion |
