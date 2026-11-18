# Procedure

## Claude Code against llama-server (formerly E0012)

Placeholders: `${LLAMA_BIN}`, `${MODEL_DIR}`, `${HOST}`, `${PORT}`. The client command line was not recorded, so the client step below is described, not scripted.

1. Start the server (second launch, the one the client used). The first launch was identical except `-c 262144`, which ran out of GPU memory.

```
${LLAMA_BIN}/llama-server -m ${MODEL_DIR}/flash-next/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf --host ${HOST} --port ${PORT} --alias local-flash-next -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on -c 196608 -np 4 --kv-unified -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --spec-type none --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4 --load-mode none
```

2. Wait for the health endpoint to answer 200 (52.3 s in the observed run).
3. Direct request: POST the body in `artifacts/direct-request.json` to the server's Anthropic-format messages endpoint. The URL path and the script used were not recorded.
4. Client: run Claude Code 2.1.319 in print mode with JSON output, model name `local-flash-next`, its API base URL set to `http://${HOST}:${PORT}`, in a sandbox holding `calc.py` (`add(a, b)` returning `a - b`) and a test asserting `add(2, 3) == 5`, with the prompt "Fix the failing test in this directory. Run pytest to confirm. Do not modify the test."
