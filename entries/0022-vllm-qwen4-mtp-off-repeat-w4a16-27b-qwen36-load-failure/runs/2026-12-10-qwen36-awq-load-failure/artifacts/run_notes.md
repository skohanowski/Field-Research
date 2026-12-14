# Run vllm-qwen36-35b-awq-tp2

- started: 2026-12-10T20:01:01Z  cap: 60 min (2 x 30 min estimate)  deadline: 2026-12-11T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:2fad6139c2ea9e9e4538adc73fcd673bc9d314326ffff2bf4487503662dd8012, model <models>/vllm/Qwen3.6-35B-A3B-AWQ-4bit, arm vllm-qwen36-35b-awq-tp2, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 65536, max-num-batched-tokens 2048, port 8401, alias qwen36-35b-a3b-awq
- planned cells: warmup single12k_cold single12k_warm x4_cold x4_warm (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt


## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=0; error lines (Traceback / EngineCore failed)=7
- MTP created (derived from the log lines above): no
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 16]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[12, 12]
- sampler: 3 samples (0 healthy), coverage 3..64 s of 118 s, max gap 31 s
memory record: incomplete (3 samples but none taken while the server was healthy)

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=167574.240236 epoch=1796932565.389850352 written_utc=2026-12-10T20:01:01Z carried_from=$HOME/perf-work/results/vllm-factors-20261210-night-now/.kmsg_carry.txt

## Outcome (2026-12-10T20:03:22Z)
status: failed
reason: watchdog server_died: server process/container gone while the run was active; container died or run aborted during boot (poll exit 1): Exception: WorkerProc initialization failed due to an exception in a background process. See stack trace for root cause. raise RuntimeError( RuntimeError: Engine core initialization failed. See root cause above. Failed core proc(s): {}; kernel GPU events: none
