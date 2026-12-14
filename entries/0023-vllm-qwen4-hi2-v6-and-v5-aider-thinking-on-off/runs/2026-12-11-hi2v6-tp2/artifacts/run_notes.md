# Run vllm-qwen4-hi2v6-tp2

- started: 2026-12-11T02:58:44Z  cap: 415 min (arm cap: legacy labels 2 x 190 min estimate; stage labels load allowance + the stage caps; expected 190 min)  deadline: 2026-12-11T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:71fbd0e0d14a3d748d163f2f9802dd7b17f575e899d26467216697c242d14c88, model <models>/vllm/Qwen4-35B-A3B-HI2-v6-4bpw, arm vllm-qwen4-hi2v6-tp2, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 65536, max-num-batched-tokens 4096, port 8401, alias qwen4-35b-hi2
- planned stages: s1_speed s2_aider_off_t0 s3_aider_think s4_aider_off_official (speed cells: warmup then the cells of the stage, --vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp; aider stages: see stages/<stage>/); arm cap = load allowance + stage caps
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-11T03:01:46Z healthy after 181 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 
- stage s1_speed: ok (all 4 cells complete with valid rows: single12k_cold single12k_warm x4_cold x4_warm)
- stage s2_aider_off_t0: ok (60 of 60 exercises, error_outputs 0; passed_within_2_tries_of_60: 15 of 60 (test_cases 60) first_try_passes: 5 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 0 wall 1023s)
- stage s3_aider_think: completed_with_errors (aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 40 of 60 (test_cases 60) first_try_passes: 16 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 3 wall 4481s)
- stage s4_aider_off_official: completed_with_errors (aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 17 of 60 (test_cases 60) first_try_passes: 7 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 1 wall 974s)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=658; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-11 04:51:44 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.36, Accepted throughput: 50.80 tokens/s, Drafted throughput: 74.79 tokens/s, Accepted: 508 tokens, Drafted: 748 tokens, Per-position acceptance rate: 0.864, 0.495, Avg Draft acceptance rate: 67.9%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=1272660 accepted=838102
- result rows (cells/*/bench.jsonl): 35 rows, 0 with draft_n > 0 (single12k_cold 0/3; single12k_warm 0/4; x4_cold 0/12; x4_warm 0/16)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[30737, 30737]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 225 samples (219 healthy), coverage 3..6780 s of 6785 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=185775.886022 epoch=1796957924.442438393 written_utc=2026-12-11T02:58:44Z

## Outcome (2026-12-11T04:52:20Z)
status: partial
reason: 2 of 4 stages ok: s1_speed=ok s2_aider_off_t0=ok s3_aider_think=completed_with_errors s4_aider_off_official=completed_with_errors; kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  x4_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  x4_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
