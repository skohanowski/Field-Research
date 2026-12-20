# Run 2026-12-20-luna

- Start and end (UTC): the first ask is logged at 2026-12-20T00:43:55Z and the last at 2026-12-20T00:59:26Z in the arm's batch log (a log line is written when an ask finishes, so the true start is a few seconds earlier). The batch log is published unchanged as `artifacts/batch.log`; the folder name carries the UTC date of the first ask.
- Checker: `luna`, called as `codex exec -m gpt-6-luna -s read-only` (Codex command line 0.178.0, reasoning effort medium per the header line of each ask). Hosted model, called from a client; no local server, no local GPU workload.
- Asks: 252 of 252 done, one ask per item, wording and repeat (3 repeats, order: repeat, then item, then wording), 42 items, 2 wordings, so 84 asks per repeat. No ask failed (0 failed calls). Nothing was retried or swapped.
- Pauses: the runner stops itself after a time budget of 420 s per invocation and the same command is run again to continue; this arm paused and resumed 3 times (the PAUSED lines of the batch log).
- Family rule: No natural item skipped: Luna took all 42 items. The arm skipped 0 items: none.
- Seconds per ask (all asks): mean 3.661 s, median 3.27 s, max 10.461 s, total 922.617 s.
- Unreadable answers: 6: N05__new__r2 (unknown_id); N05__new__r3 (missing_id); N14__new__r2 (missing_id); P16__new__r2 (missing_id); P16__new__r3 (missing_id); P16__old__r3 (missing_id). An unreadable ask is counted as neither a catch nor a miss and was not retried.
- Model proof: 252 of 252 calls proven, 0 failed; see environment.md for what the proof is.
- Frozen prompts, answer key and the two phrasings of the rule: Not published (private project text, cannot be scrubbed). The answer text of each ask is also Not published (it quotes the prompts). `artifacts/asks.jsonl` holds only the parsed verdict words per ask (line id to CONFIRMED, CONTESTED or REOPENED; `first_check_word` for the two kinds of first check), the readable flag and seconds.
- Files: `artifacts/batch.log` (arm log, copied unchanged), `artifacts/asks.jsonl` (per ask, no text). Sources: the figures come from `../../artifacts/matrix-report.json` (the report of the arm) and from the per-ask result files, summarised in `artifacts/asks.jsonl`; `results.jsonl` has one line per report cell (wording and item class).
