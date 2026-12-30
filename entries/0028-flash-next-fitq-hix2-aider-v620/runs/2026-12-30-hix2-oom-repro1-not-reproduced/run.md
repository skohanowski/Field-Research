# Run 2026-12-30-hix2-oom-repro1-not-reproduced

## Failures and gaps first

- The crash was not reproduced. This attempt is a failed attempt to reproduce, published as such. No fatal error occurred in about 43 min of server time (last trace tick at 2,596 s) under 42.2 min of load.
- Launch 1 failed before it served anything, for a reason unrelated to the crash: the instrumented binary had been built with `-Dbuild-hip=false`, which embeds an empty blit module, and the first request ended in `error.Unsupported` (`artifacts/launch1-hix-instr.log`, line 18 and following). The binary was rebuilt with `-Dbuild-hip=true` (about 21 min) and launch 2 used the rebuilt one.
- The load was random-word prompts and a synthetic fill, not aider. Waiting requests were present in only 140 of 20,261 trace lines (maximum 3). The later reproduction (run 2026-12-30-hix2-oom-repro2-reproduced) crashed with a real queue, so this load probably lacked the condition that matters; that link is inferred.
- Two of the three load phases ended on the load generator's own timeout (900 s for one thinking request, 161 s for another) before their time limit. Cancelled requests carry no server counts.
- The full server log of launch 2 (12.9 MB) is published as `artifacts/full-server-log.txt.gz` (home directory, loopback address and user name replaced by placeholders); the counts below were recomputed from it with `artifacts/div.py` (and plain counting of `ev=evict_end` lines) on 2026-12-30.
- Environment: not captured at run time; see environment.md.

## What this run is

- Instrumented hix2: upstream fba1ca4 plus a `HIX2_KV_TRACE=1` trace (one log line per second with the free-block, radix-block, waiting and eviction counters of both tensor-parallel ranks, plus events for evictions, cancels and allocation failures). Binary names and hashes: the unusable build without HIP `c20c4c40...`, the rebuilt `f8c829b79ee4...` (prefixes only, as recorded in the operator's notes; the full hashes were not kept in the files copied here).
- Server flags as in the first window (`--max-active-seqs 4 --max-seq-len 49152`, KV int8, 196,736-token pool, 14 snapshots), `HIX2_KV_TRACE=1`. Script: `artifacts/serve-instr-hip.sh` (model directory replaced by `<models>`).
- Load: a fill phase (38 requests of about 8,000 prompt tokens, 16 output tokens, 309,209 prompt tokens, 366.1 s), then mixed load A (4 clients, shared prefixes, 35 requests, 186,994 prompt and 60,041 completion tokens, 1,266.3 s) and mixed load B (33 requests, 129,173 prompt and 43,428 completion tokens, 900.2 s, 5 client cancels). Summaries: `artifacts/load-*.out`. All requests used the aider-like wire form: not streamed, `enable_thinking` true, `max_tokens` 49,152 in the mixed phases.
- Counts from the full trace (recomputed): 20,261 trace lines carry both ranks, 0 of them differ in `free_l0`, `free_gmin` or `radix_blocks`; 8,952 evictions (`evict_end` lines); `radix_evict_total` 26,026 blocks at the end; `cancelled_total` 13; `preempt_total` 0 throughout. The first eviction came at server time 228 s (`radix_evict_total` 552). After it, rank 0's `free_l0` was 0 in 1,040 of 2,205 tick lines and at most 500 of 12,296 blocks in 2,082 of them (median 13), so the pool was saturated for most of the run.
- Host and kernel monitor (`artifacts/monitor2.log`, 182 lines, one per 15 s): junction temperature at most 60 C, MemAvailable at least 42.0 GiB (the monitor prints kB divided by 1,048,576), 0 amdgpu error, fault, reset or timeout lines in the kernel log. The server was stopped with SIGTERM by its pid and exited cleanly, per the operator's note (not recomputed).
- Launches used: 2 of the 3 allowed.

## Not established

- Why this load did not crash while the aider-like load did is not established. Counts only: waiting requests 140 of 20,261 lines here, against waiting at 1 to 5 at the first divergence in each of the two reproduced crashes.

## Scrubbing

Home and work paths became `$HOME` or `<work>`, the model directory `<models>`, local addresses `localhost`. Nothing else was edited.
