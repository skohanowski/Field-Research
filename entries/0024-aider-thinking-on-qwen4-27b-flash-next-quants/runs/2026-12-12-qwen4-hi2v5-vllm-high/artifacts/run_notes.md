# Run vllm-qwen4-hi2v5-tp2-aider

- started: 2026-12-12T15:38:25Z  cap: 165 min (arm cap: legacy labels 2 x 80 min estimate; stage labels load allowance + the stage caps; expected 80 min)  deadline: 2026-12-14T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:71fbd0e0d14a3d748d163f2f9802dd7b17f575e899d26467216697c242d14c88, model <models>/vllm/Qwen4-35B-A3B-HI2-4bpw, arm vllm-qwen4-hi2v5-tp2-aider, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 65536, max-num-batched-tokens 4096, port 8401, alias qwen4-35b-hi2
- planned stages: s1_aider_think07_q4 (speed cells: warmup then the cells of the stage, --vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp; aider stages: see stages/<stage>/); arm cap = load allowance + stage caps
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-12T15:41:32Z healthy after 186 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 
- stage s1_aider_think07_q4: completed_with_errors (aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 36 of 60 (test_cases 60) first_try_passes: 13 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 7 wall 3815s)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=381; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-12 16:45:01 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.51, Accepted throughput: 78.70 tokens/s, Drafted throughput: 104.20 tokens/s, Accepted: 787 tokens, Drafted: 1042 tokens, Per-position acceptance rate: 0.889, 0.622, Avg Draft acceptance rate: 75.5
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=910647 accepted=625189
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[31396, 31396]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 133 samples (127 healthy), coverage 3..3997 s of 4001 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=265584.696697 epoch=1797089904.797267135 written_utc=2026-12-12T15:38:25Z carried_from=$HOME/perf-work/results/think07-aider-20261212-r2/.kmsg_carry.txt

## Outcome (2026-12-12T16:45:37Z)
status: partial
reason: aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 36 of 60 (test_cases 60) first_try_passes: 13 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 7 wall 3815s; kernel GPU events: none
