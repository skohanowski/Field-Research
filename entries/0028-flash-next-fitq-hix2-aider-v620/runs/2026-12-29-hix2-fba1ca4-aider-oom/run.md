# Run 2026-12-29-hix2-fba1ca4-aider-oom

## Failures and gaps first

- The aider stage failed. hix2 died with `fatal error from serveHttpLoop: OutOfMemory` at 2026-12-29T22:43:49Z, 22.8 min (1,370 s) after the stage started. 19 of 60 exercises had finished; there is no score and the 19 are partial only.
- Nothing noticed the dead server. The harness of this window had no server check; aider kept retrying against a closed port (250 connection errors, 5 protocol errors, 53 answered requests in total) for 5 h 22 min until the operator ended the runner with SIGKILL at 2026-12-30T04:05:46Z. The recorded stage status is `failed`, aider rc 137, wall 20,687 s.
- The server log of this run holds no per-step trace and no stack trace (the `HIX2_KV_TRACE` instrumentation did not exist yet). The cause of this crash was therefore never read from its own log: it is inferred from the two reproductions in the diagnostic runs of this entry. See the README.
- That this crash was the same event as the two reproduced ones is inferred and has a timing mismatch. It came 1,493 s after server launch (22:18:56Z to 22:43:49Z) with 53 answers served (148,207 prompt and 58,130 completion tokens, recomputed from `artifacts/aider/wire_requests.jsonl`); 9 of those 53 answers carry no reasoning (the `reasoning_chars` field is exactly 2, 201 to 365 completion tokens), so this unpatched, uninstrumented run already showed that behaviour. Without the patch there is also a risk of wrong output with no error once the ranks have evicted differently (shown in CPU tests on the old code, not observed on the cards; operator notes TRACE.md and FIX.md, not published here). In the two other runs with the same flags under aider load, the first eviction came at about 1,839 s of server time (second reproduction, launch B) and 1,844 s (scored run), after roughly 290,000 to 340,000 tokens. Nothing in this window shows a saturated pool; the unseeded exercise order differs between runs and could fill the pool faster, which was not measured.
- The restore of the production service was not done by this window: its record ends at `RESTORE_STATUS=PENDING`. It was done at the end of the second window.
- No speed cells, no quality cells and no second server session were run; the harness plan for this window was cut to the aider stage (`--only`).
- `kernel_events.txt` says `unknown`: the window did not end through its own stop path, so the kernel log of the interval was not read by the harness.
- The harness that ran this window had not passed its independent review. The owner waived that review for this aider run only; see the README.

## What this run is

- Label `hix2-fba1ca4`, window tag `w221817`. hix2 at upstream commit fba1ca4ac8950d1295f6fcbcbd8c36448a9827ac, binary sha256 `491b24f1522bd21523af23844a09b299d63e1cd8aa7ed802cdd3a89f6a5999b7`, no patch, no instrumentation.
- Server: `hix2 serve` on both cards (`--gpus 0,1 --p2p off --speculator none --no-vision --kv-cache int8 --max-active-seqs 4 --max-seq-len 49152`, port 8410), checkpoint Qwen3.8-Flash-Next FITQ 3.21 bpw (98.523 GiB file). Banner: tensor parallel 2, chunk 896, KV int8, 12,296 blocks of 16 tokens per layer shared by the 4 sequences (196,736 tokens), 14 VRAM prefix snapshots, megakernel off, no speculator. Full command line: `artifacts/server.json`.
- Times (UTC): service stop issued 2026-12-29T22:18:18Z; the harness's own tests 22:18:39Z to 22:18:53Z; server launched 22:18:56Z, healthy 22:20:46Z (110.3 s); aider stage 22:20:59Z to 2026-12-30T04:05:45Z.
- The 60 exercises of `method/aider-subset60.txt`, aider 0.86.3.dev commit 5dc9490, whole-file format, 2 tries, 4 threads, request timeout 600 s, thinking on (`enable_thinking` true in the request body), temperature 1.0, top_p 0.95, top_k 20, `max_tokens` 49,152. Settings the engine cannot take as the reference did are listed in `artifacts/aider/stage_settings.txt` and in the README. Command: `artifacts/aider/command.txt`.
- Wire capture: `artifacts/aider/wire_requests.jsonl` holds the parameters, status, token counts and elapsed time of every HTTP attempt, no message text. 309 attempts: 53 HTTP 200, 250 ConnectError, 5 RemoteProtocolError, 1 ReadTimeout.
- The 19 finished exercises, with their finishing time after the stage start, are in `artifacts/aider/exercise_finish_times.tsv` and `artifacts/aider/exercise-results.tsv`; the last finished at 1,351 s. Of the 19, 18 passed within 2 tries and 12 on the first try. Those 19 are the exercises that happened to finish early; they are not a sample of the 60 and the counts must not be read as a score or a pass rate.

## Other records in this run folder

- `artifacts/tests/`: hix2's own tests without a server, run at the window start with this binary: smoke (7 PASS lines), fitq (67), qwen4 (35), each rc 0. They passed and did not predict the crash.
- `artifacts/calib_hix2.json`: the harness's prompt-size calibration (3.4149 characters per token from two points). It served the speed cells, which were not run.
- `artifacts/service/`: stop record of the production llama.cpp service (`S1_state.txt`: both cards held 29.45 and 30.31 GiB before the stop and 0.02 GiB after the drain; `stops.log`), and `RESTORE_STATUS.txt` as this window left it (PENDING). One line of `S1_state.txt` that listed local addresses and ports was replaced by a note.
- `artifacts/server-log-excerpt.txt`: the first 60 lines of the server log and the lines that match warn, fallback, mailbox, OOM, error or fail, including the fatal line. The full log (8 KB) is short because the crash came early; it is published whole as `artifacts/full-server-log.txt`.
- `artifacts/aider/aider-results.jsonl`: the result file of each of the 19 finished exercises (counts and token totals, no message text).

## Not established

- Why the server died is not established from this run's own files; see the README for what the later runs support.
- Whether any of the 19 finished replies was produced from damaged KV state is not known. The analysis of the unpatched code says a damaged block table is possible once the two ranks have evicted different prefixes; the operator's notes on the crash report no amdgpu kernel line, but the harness's own kernel-event record of this run is `unknown`, and no check of these replies for such damage was made.
- Order of exercises was not seeded, so it differs from every other run.

## Scrubbing

Home paths became `$HOME` or `<work>`, the model directory `<models>`, local addresses `localhost`. `chunk_log` and `chunk_ms` were left out of the wire rows by the exporter for size. Nothing else was edited.
