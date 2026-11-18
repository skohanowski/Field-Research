---
title: "Claude Code against llama-server: HTTP 500 from the chat template"
date: 2026-11-08
outcome: unresolved
hardware: v620x2-vm
tags: [claude-code, llama.cpp, chat-template, jinja, anthropic-api, qwen3.8-flash-next, iq3_xxs, rocm]
summary: Claude Code 2.1.319 got HTTP 500 on 11 of 11 requests of one session against llama-server serving Flash-Next, each with a Jinja error from the model's chat template saying the system message must be at the beginning (the request as sent was not saved, so the cause is observed, not shown), while a direct Anthropic-format tool call to the same server worked; no fix was tried.
formerly: [E0012]
---

## Takeaway
Claude Code 2.1.319 did not complete a single turn against a local llama-server serving Flash-Next (IQ3_XXS) through its Anthropic endpoint: all 11 requests of one session returned HTTP 500 with `Jinja Exception: System message must be at the beginning.`, raised by the model's own chat template. A hand-written Anthropic-format request with one tool, sent to the same server, worked and returned a tool call. The template accepts system or developer messages only at the start of the message list, and the client's logged first request has a system-role message after its first user message; which component puts it there (the client or the server's conversion) was not established, and no template, client or server change was tried, so there is no tested workaround.
Confidence: one session, one server instance, no repeat; the request as sent on the wire was not saved, so the cause is observed, not shown.

## Setup
| label | engine, build | model | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| server, first launch | llama.cpp ROCm, build 12190 (f7591a6a0) | Flash-Next UD-IQ3_XXS | `-c 262144` | 2 | see [hardware profile](../../hardware/v620x2-vm.md); runtime of this server not recorded | none at run; profile captured after, 2026-11-10 |
| server, second launch (used by the client) | llama.cpp ROCm, build 12190 (f7591a6a0) | same | `-c 196608` | 2 | same | same |
| client | Claude Code 2.1.319, print mode, JSON output, model name `local-flash-next` | served by the second launch | endpoint pointed at the server | none (client only) | not recorded | none |

Common server flags: `-ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none -np 4 --kv-unified -b 4096 -ub 1024 -ctk q8_0 -ctv q8_0 -fa on --spec-type none --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0`, with the model's embedded chat template (no template file given). Full command lines: `artifacts/server-cmdline-first.txt`, `artifacts/server-cmdline-second.txt`. Both cards report 30704 MiB. The client command line and its environment variables were not recorded.

## Results
| config | scenario | figures | status | source |
|---|---|---|---|---|
| server, first launch | start with `-c 262144` | out of memory reserving compute buffers (4152.36 MiB on device 0, 2400.80 MiB on device 1); server exited 46.1 s after launch | failed: `failed to allocate compute pp buffers`; no client was started against it | artifacts/server-first-launch-excerpt.log |
| server, second launch | start with `-c 196608` | healthy 52.3 s after launch; one allocation failure on device 0 (3208.61 MiB) during reservation, then compute buffers of 1851.06 MiB and 1852.30 MiB | worked; why the context was lowered is not recorded | artifacts/server-second-launch-excerpt.log |
| server, second launch | direct Anthropic-format request: one user message, one tool (`get_weather`), `tool_choice: auto`, no system message | `stop_reason: tool_use`, call for `{"city":"Paris"}`, 283 input and 26 output tokens | worked | artifacts/direct-request.json, artifacts/direct-response.json |
| client + second launch | Claude Code session: "Fix the failing test in this directory. Run pytest to confirm. Do not modify the test." in a two-file sandbox | 11 of 11 requests returned HTTP 500 (exceptions logged 70.5 s to 253.3 s after launch); `num_turns` 1, 0 tokens, session duration 182961 ms | failed: `terminal_reason: api_error`, status 500 | artifacts/client-result-excerpt.json, artifacts/server-since-client-start.log |

The client also printed `[claude-code:unrecognized_model]` for the model name `local-flash-next` on stderr (artifacts/client-stderr.txt); requests were still sent. No throughput or quality figure was measured.

## What went wrong
- **Symptom.** Every request in the session was answered with a 500 whose text is the template exception at template line 110, column 28. Eleven rejected requests are consistent with a first request plus ten client retries at growing intervals, but the client transcript that would confirm this is not published.
- **What the template does.** System and developer messages are merged into one system block only while they form a prefix of the message list; any such message later in the list raises (`artifacts/chat-template-excerpt.jinja`).
- **What the client sent.** The logged first request lists a `user` message at index 0 and a `system` message at index 1 beginning "# Environment"; the Anthropic `system` parameter (two text blocks) is a separate field (`artifacts/client-request-shape.json`). How llama-server converts such a request into the template's message list was not recorded.
- **What was tried.** Only the two server launches and the two requests above. No template file or override, no change to the message layout, no other client version, server build or model was tried, and the session was not repeated.
- **Resolution.** Unresolved. Unknown: whether another Claude Code version, another server build or another system-message layout triggers the same exception.

## How we know
The exception text appears in the client result record and 11 times in the server log from the client's first request onward. The raising statement sits in the saved template at the reported line and column. The direct request ran against the same server instance before the client run; its exact time is not recorded. The client transcript (it holds account identifiers, an email address and the full prompt text), the client configuration directory, the Python environment and the sandbox's git directory are not published.

## Sources
Files in [artifacts/](artifacts/): server command lines and log excerpts, client result excerpt and stderr, client request shape, chat-template excerpt, direct request and response, and the server log from the client's start. Commands in [procedure.md](procedure.md). There is no `runs/` folder: the session produced no measurement file.
