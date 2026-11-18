---
status: unverified
---

# Stall isolation with SDMA off: two fresh servers, nine cold four-stream calls each (unverified)

Run status is `unverified`: both server instances (E2, E2b) completed all nine cold four-stream calls, 36 of 36 streams each, and no stall occurred (`results.jsonl:1-2`). The figures were recomputed from the client rows, which is a cross-check and not verification. Only the cell `x4_cold` has data; the other cells were not run and have no lines. This is the control of the SDMA-on servers E1 and E1b in [the SDMA-on stall-isolation run](../2026-11-09-stall-isolation-sdma-on/).

## Purpose

Test whether the stall that hung two fresh SDMA-on servers under the first cold four-stream call (run `2026-11-09-stall-isolation-sdma-on`) also occurs with `HSA_ENABLE_SDMA=0`, on the same four-slot flags and the same load loop.

## Differences from procedure

- Two server starts (E2 at 12:07:53Z, E2b at 12:38:06Z), each loaded with a loop of nine cold four-stream calls, seeds 0 to 8 (`artifacts/loadloop.sh`, `artifacts/E2-loadloop.log`, `artifacts/E2b-loadloop.log`). Every call was cold (`cache_n` median 0). No single-stream, warm or aider cell, no monitoring loop, no sampler. A thermal and memory guard ran about every five minutes (`artifacts/E2-guard.log`, `artifacts/E2b-guard.log`).
- The server command line equals the SDMA-on servers' apart from the environment prefix `HSA_ENABLE_SDMA=0` (`artifacts/E2-argv_launched.txt`); the process environment read after launch holds `HIP_VISIBLE_DEVICES=0,1` and `HSA_ENABLE_SDMA=0` (`artifacts/E2-env_seen.txt`, `artifacts/E2b-env_seen.txt`).
- E2b carried a second client load that E2, E1 and E1b did not: a script issued one streaming chat request every 57 s or so, 12 in all from 12:39:10Z to 12:49:38Z, each with a unique prompt of 7000 generated words and a 300-token limit, and cut it client-side after 12 s with `curl --max-time 12` (`artifacts/cancel_pat.sh`, `artifacts/E2b-cancel_pat.log`). The server log of E2b holds 12 `cancel task` lines, the log of E2 none (`artifacts/E2b-cancel-lines.txt`). The cold four-stream calls of E2b therefore ran beside intermittent cancelled requests, so E2b is not the same load as E1 and E1b; E2 is. The unique-prompt tokens, and their effect on the cache and on the E2b figures, were not measured.
- Per-call time and throughput are not comparable with the matrix run's four-stream cells without care: this loop ran back to back on a fresh server with an unknown page-cache state.

## Outcome

- **E2.** 36 of 36 streams `ok`; 34 ran to the 400-token limit. First token median 31.77 s (15.41 to 41.64), decode median 10.39 t/s (7.22 to 13.91), call wall time 68.7 to 71.3 s (`artifacts/E2-client-rows.jsonl`, `results.jsonl:1`). Final counters: 14258 tokens predicted, 3717 decode steps (`artifacts/E2-final_metrics.txt`).
- **E2b.** 36 of 36 streams `ok`; 34 ran to the limit. First token median 35.45 s (15.41 to 55.89), decode median 9.87 t/s (7.29 to 14.03), call wall time 67.8 to 84.6 s, the first call being the slowest (`artifacts/E2b-client-rows.jsonl`, `results.jsonl:2`). Final counters: 14235 tokens predicted, 3722 decode steps (`artifacts/E2b-final_metrics.txt`).
- **Not established.** That the absence of a stall in 18 calls is due to SDMA being off: the SDMA-on counterparts hung on their first call, but two servers per setting do not exclude other differences between the starts.

## Sources

Copied into `artifacts/`: `launch.sh` and `loadloop.sh` (parameterised copies, not the as-run files), `experiments-timeline.txt`, for each server the argv, environment, load-loop log, guard log, final metrics and client rows (`E2-*`, `E2b-*`), and `E2-E2b-server-log-head.txt` (the build line of each server log), `cancel_pat.sh`, `E2b-cancel_pat.log` and `E2b-cancel-lines.txt` (the cancelled-request pattern of E2b).
