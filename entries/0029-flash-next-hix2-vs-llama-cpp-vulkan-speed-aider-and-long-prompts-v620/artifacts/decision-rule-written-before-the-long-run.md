# Decision rule, written before the long-prompt run

Source: sections 3 and 4 of the run's plan file (`PLAN.md` of the hix2-long run; file time 2026-12-30T23:09:22Z, 37 minutes before the Flash-Next service was stopped at 23:46:34Z; the plan file itself is not published). Only the sentences below are copied, scrubbed, with one wording change (the name of the short-prompt cell, which is `short_during_long_prefill` throughout this entry). Section 4 is quoted in full.

## From section 3 (what counts as an answered stream, and warm and cold flags)

A stream is ANSWERED only if it ended by length at exactly its max_tokens (finish_reason `length`, completion_tokens = max_tokens; 400, the short prompts 100): ...

A cold row with more than 64 cached tokens, a warm row reusing under half (NOT_WARM, figure withheld), wrong needles and crossed codes are flags, never a silent OK.

## Section 4

**4. Decision rule, written before the run** (applied mechanically by `summarize_long.py`, same constants)
- *hix2 meets four at 96K* (R1; V, K or X), `x4_96_cold_s1` and `x4_96_warm_s1` both: **C1** all four streams answered to the end (finish_reason `length`, 400 tokens); **C2** every stream at least 4 of 5 needles and no crossed codes; **C3** median decode at least 5.0 t/s on the cold AND on the warm cell; **C4** no preemption, no cancelled request (`hix2_requests_cancelled_total` delta), no HTTP error (`hix2_http_errors_total` delta), no ring overflow, radix warning, out-of-memory or log `error` line in the cell's log slice, no KFD eviction, no kernel GPU event, AND the stability data present (before and after snapshot with hix2 metrics, KFD evicted_ms, log slice, kernel events file): missing data is `NOT COMPARABLE (stability data missing)`, never a pass (with a real failure beside it the failure stays and the gap is named). A cell cut by the time cap is NOT COMPARABLE. Else DOES NOT MEET with the failed criterion.
- *meets four at 128K* (R2): `x4_128_cold_s1` on K, C1 to C4 (cold only). *meets four at 192K* (R2b): `x4_189_cold_s1` on X (four streams of 188,881 tokens), C1 to C4 (cold only).
- *faster than llama.cpp at 96K* (R3): FASTER only if on every seed both arms ran (one in the default run), `single96_cold` has TTFT at most 0.90 x L and decode at least 1.10 x L (10 percent is outside the 4 percent spread between published L repeats), AND `x4_60_cold` has aggregate output t/s at least 1.00 x L (one seed per cell in the default run; if the second seeds were switched on, every seed both arms ran counts), with needles at least 4 of 5 on BOTH arms. A seed is NOT COMPARABLE (not NOT FASTER) if L did not answer to the end, L has fewer than 4 of 5 needles, a cold row reports more than 64 cached tokens, or the cell was cut by the time cap. Both parts failing is NOT FASTER, one is MIXED, any NOT COMPARABLE part or missing rows make the verdict NOT COMPARABLE. R3 compares engine AND quant (section 1: L UD-IQ3_XXS 83.6 GB against FITQ 3.21 bpw 105.8 GB). If hix2 meets four at 96K and L cannot (it cannot hold them), that is a capability result separate from speed.
