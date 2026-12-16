# FIX-R2.md (excerpt: the defect, the one-line change and the lines looked at; later sections on deadlines, the proof-word change and review cycles omitted)

## Defect
watch.sh builds the health URL of the llama engine from LLAMA_PORT, the port of the live flashnext.service, not of the test server.
- N = $RUN1
- N/common.sh:38 `LLAMA_PORT=8400`; N/common.sh:39 `VLLM_PORT=8401`. The Flash Next test server runs on 8401 (N/cells.sh:22 comment and N/cells.sh:15-16 already use VLLM_PORT).
- N/watch.sh:16 (llama branch): `URL=http://localhost:$LLAMA_PORT; HURL=$URL/health` -> the poll at watch.sh:56 (`h=$(curl ... $HURL)`) went to a closed port while flashnext.service was stopped for the night.
- N/watch.sh:62-64: `hfail` counts non-200 polls, `[ $hfail -ge 3 ] && trip hang`; N/watch.sh:66: the counter resets when cell.active is absent, which is why the single-stream cells escaped.
- N/fn-iq1m-base-speed/watch.log: `03:05:11Z watchdog start engine=llama ...` / `03:10:12Z WATCHDOG TRIP kind=hang detail=health/models endpoint not 200 on 3 consecutive polls (last=000) during x4_cold seed 0 1797304139` / `03:10:38Z watchdog stop rc=0`. A busy, healthy server was killed; the mtp-speed arm tripped the same way.
Verified by reading those three files before changing anything. (watch.sh is byte-identical to the recorded r2 file and to fn-mtp-sidecar's, where port 8400 was right; the harness never moved it.)

## Changes (N2 = this folder; line numbers are N2's)
1. watch.sh:16 (the defect)
   old: `if [ "$ENGINE" = llama ]; then URL=http://localhost:$LLAMA_PORT; HURL=$URL/health; ...`
   new: `if [ "$ENGINE" = llama ]; then URL=http://localhost:$VLLM_PORT; HURL=$URL/health; ...`
   Effect: URL also feeds sig() (/metrics) and evidence() (/slots, /metrics, health.txt), now all on 8401.
2. run_all.sh:20 ORDER
   old: `ORDER=(fn-iq1m-base-t07 fn-iq1m-base-t10 fn-iq1m-base-speed fn-iq1m-mtp-speed fn-iq1m-mtp-t07 fn-iq1m-mtp-t10)`
   new: `ORDER=(fn-iq1m-base-speed fn-iq1m-mtp-speed fn-iq1m-mtp-t07 fn-iq1m-mtp-t10)` + a dated comment.
   ORDER drives do_run (:176), the dry-run plan, fn_arms_launched, arm cleanup, the finish_trap skip bookkeeping and the SUMMARY lines.
3. summarize.py:25 ORDER
   old: six labels; new: `["fn-iq1m-base-speed", "fn-iq1m-mtp-speed", "fn-iq1m-mtp-t07", "fn-iq1m-mtp-t10"]` (default label list of the end-of-run SUMMARY_TABLE.txt).

## Looked at, not changed
- common.sh:42 ARM_ORDER (six labels): defined and never used anywhere (grep), left as is.
- run_vllm_tp1.sh:37 allowlist (six labels): it only refuses other labels; the sequencer decides what runs; left as is.
- Admission/spacing/caps (common.sh admit_s, cap_s, run_all.sh do_run) are per arm and do not count arms; no change. Nothing hard-codes "20261214": ON is derived from the script path (common.sh:5); MARKER=$ON/LAST_START, a2_gate/read_status use $ON; the only mentions are the drafting_proof.py docstring and the KNOWN-LIMITATIONS.md / VERIFY.md / SPEC.md headings. LAST_START in N2 starts absent; N's marker (1797304810 = 2026-12-15T03:20:10Z, long past) is not in OLD_MARKERS and not needed for the 900 s spacing.

## Other uses of LLAMA_PORT in N2
- common.sh:38 definition.
- common.sh:238 (server-free precheck): `ss -ltn | grep ":($LLAMA_PORT|$VLLM_PORT)\b"` refuses a start while anything listens on 8400 or 8401. Checks both ports on purpose; cannot point a check at the wrong server; it runs after flashnext.service is stopped, as in the first night.
- sampler.sh:18 `${HEALTH_PORT:-$LLAMA_PORT}`: start_fn_vulkan.sh sets HEALTH_PORT to 8401 for the test server (confirmed by the sampler.sh comment, written 2026-12-12); fine, but it falls back to 8400 if HEALTH_PORT is ever unset (not the case for these arms). Not changed.
- cells.sh:22 comment only (cells use VLLM_PORT). No other use (grep over *.sh *.py tests/).
