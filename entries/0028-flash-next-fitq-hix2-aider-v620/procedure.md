# Procedure

What the operator's harness did on 2026-12-29 and 2026-12-30. The harness scripts (the GPU window harness, the aider capture wrapper, the load clients) are not in this repository, so this is a description, not a runnable script. Paths, ports and model names below are placeholders.

## Preconditions
- The production Flash-Next service (llama.cpp) was stopped by the harness at the start of the first window (a recorded pending stop, with the owner's marker file in the window folder) and stayed stopped across the crash investigation. The second window took over that pending stop and restored the service at its end (unit started, health read, model list and one chat request checked).
- One hix2 server at a time on port 8410; a minimum gap of 930 s between hix2 starts (recorded in a shared marker); a guard before each step for thermal margin, host memory and new amdgpu kernel events; the server's environment built with `env -i` and an explicit list (PATH, HOME, LANG, and in the second window and the diagnostic runs `HIX2_KV_TRACE=1`).

## hix2 server
```
env -i PATH=... HOME=<state>/hix-home LANG=C.UTF-8 [HIX2_KV_TRACE=1] <hix2 binary> serve <model dir> \
  --offline --gpus 0,1 --p2p off --speculator none --no-vision --kv-cache int8 \
  --host localhost --port 8410 --served-model-name flashnext-fitq --hsaco-dir <hsaco dir> \
  --max-active-seqs 4 --max-seq-len 49152
```
The small-pool launches of the reproduction and the survival test used `--max-active-seqs 2 --max-seq-len 2048` (`runs/2026-12-30-hix2-oom-repro2-reproduced/artifacts/launchA/serveA.sh`). Health is polled until the server answers; the banner gives the pool (12,296 blocks of 16 tokens per layer for the full-size command).

## Aider stage
`docker run` of the `aider-benchmark` image with the 60-exercise subset mounted read-only and a settings file (`runs/*/artifacts/aider/model-settings.yml`: whole-file format, no repository map, temperature 1.0 and top_p 0.95 in the request, `top_k` 20, `enable_thinking` true and `max_tokens` 49,152 in the body), started through the capture wrapper that records request parameters and answer sizes without message text. The exact command is `artifacts/aider/command.txt` of each aider run. `benchmark.py --stats` prints the summary (`stats.txt`).

## Crash analysis
1. Read-only trace of the code paths that can return `OutOfMemory` and a CPU simulation of the two ranks' pager and radix tree (the simulation was not copied into this entry; its conclusion is quoted in the README and no figure rests on it).
2. Instrumented build with `HIX2_KV_TRACE=1`; reproduction 1 (random-word and fill load, `artifacts/load-*.out` of that run) and reproduction 2 (launch A, a queue recipe on the small pool with three clients and then six multi-turn clients with 20 percent cancels, `launchA/loadA*.jsonl`; launch B, the full-size command with aider as a load, `launchB/aider-cmd.sh`).
3. Patch 0003 (`artifacts/0003-qwen4-tp-keep-radix-state-identical.patch`), CPU tests (logs in `artifacts/cpu-tests/`), build with HIP.
4. Survival test of the patched binary on the small pool: eight load phases (s6 and x6 ended early, after 46 s and 53 s, on a client bug; only x6 was repeated, as x6b; per request client records in `artifacts/client-records/`) with the client of reproduction 2 (`runs/2026-12-30-hix2-oom-patch-survival/artifacts/clientB.py`, `driver.log`), a monitor line every 30 s, an output check of 6 prompt pairs (`outcheck.py`).
5. Scored rerun, as the aider stage above, with the patched binary.

## Derived figures
`python3 -I artifacts/recompute.py <repo>/entries` prints the wire figures, scores, McNemar tests, first-token statistics and reasoning counts from the published files (`artifacts/recompute-output.txt`). `python3 -I artifacts/extract_ttft.py <hix2 server log> <out.tsv>` made `ttft-per-request.tsv` of the second window from the full server log (`artifacts/full-server-log.txt.gz` of that run). `div.py` of each diagnostic run counts the trace lines that carry both ranks and those on which `free_l0`, `free_gmin` or `radix_blocks` differ; the evictions and final counters were counted with `grep` on `ev=evict_end` and read from the last tick line.
