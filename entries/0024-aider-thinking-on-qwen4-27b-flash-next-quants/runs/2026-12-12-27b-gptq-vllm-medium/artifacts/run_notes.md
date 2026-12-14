# Run vllm-27b-gptq-tp2-newimage

- started: 2026-12-12T14:30:41Z  cap: 375 min (arm cap: legacy labels 2 x 190 min estimate; stage labels load allowance + the stage caps; expected 190 min)  deadline: 2026-12-14T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:2fad6139c2ea9e9e4538adc73fcd673bc9d314326ffff2bf4487503662dd8012, model <models>/vllm/Qwen3.8-27B-GPTQ-4bit, arm vllm-27b-gptq-tp2-newimage, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 131072, max-num-batched-tokens 8192, port 8401, alias local-qwen-3.8-27b
- planned stages: s1_aider_think07_27b (speed cells: warmup then the cells of the stage, --vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp; aider stages: see stages/<stage>/); arm cap = load allowance + stage caps
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-12T14:33:48Z healthy after 186 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 
- stage s1_aider_think07_27b: completed_with_errors (aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 36 of 60 (test_cases 60) first_try_passes: 10 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 1 wall 3848s)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=384; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-12 15:37:53 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.71, Accepted throughput: 37.00 tokens/s, Drafted throughput: 43.20 tokens/s, Accepted: 370 tokens, Drafted: 432 tokens, Per-position acceptance rate: 0.907, 0.806, Avg Draft acceptance rate: 85.6%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=295956 accepted=257174
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[29962, 29962]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 134 samples (128 healthy), coverage 3..4029 s of 4034 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=265584.696697 epoch=1797085841.724888184 written_utc=2026-12-12T14:30:41Z

## Outcome (2026-12-12T15:38:25Z)
status: partial
reason: aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 36 of 60 (test_cases 60) first_try_passes: 10 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 1 wall 3848s; kernel GPU events: none
