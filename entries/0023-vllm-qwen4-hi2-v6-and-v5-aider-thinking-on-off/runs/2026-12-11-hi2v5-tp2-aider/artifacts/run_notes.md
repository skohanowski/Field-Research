# Run vllm-qwen4-hi2v5-tp2-aider

- started: 2026-12-11T04:52:21Z  cap: 340 min (arm cap: legacy labels 2 x 160 min estimate; stage labels load allowance + the stage caps; expected 160 min)  deadline: 2026-12-11T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:71fbd0e0d14a3d748d163f2f9802dd7b17f575e899d26467216697c242d14c88, model <models>/vllm/Qwen4-35B-A3B-HI2-4bpw, arm vllm-qwen4-hi2v5-tp2-aider, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 65536, max-num-batched-tokens 4096, port 8401, alias qwen4-35b-hi2
- planned stages: s1_speed12k s2_aider_think s3_aider_off_official (speed cells: warmup then the cells of the stage, --vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp; aider stages: see stages/<stage>/); arm cap = load allowance + stage caps
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-11T04:55:03Z healthy after 161 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 
- stage s1_speed12k: ok (all 2 cells complete with valid rows: single12k_cold single12k_warm)
- stage s2_aider_think: completed_with_errors (aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 34 of 60 (test_cases 60) first_try_passes: 8 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 7 wall 3734s)
- stage s3_aider_off_official: completed_with_errors (aider exited 0 but not 60 of 60 exercises or error_outputs above 0 (see stage_report.txt); the score is recorded; passed_within_2_tries_of_60: 20 of 60 (test_cases 60) first_try_passes: 8 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 3 wall 898s)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=466; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-11 06:12:41 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.61, Accepted throughput: 90.80 tokens/s, Drafted throughput: 112.60 tokens/s, Accepted: 908 tokens, Drafted: 1126 tokens, Per-position acceptance rate: 0.929, 0.684, Avg Draft acceptance rate: 80.6
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=1049588 accepted=671469
- result rows (cells/*/bench.jsonl): 7 rows, 0 with draft_n > 0 (single12k_cold 0/3; single12k_warm 0/4)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[30949, 30949]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 160 samples (154 healthy), coverage 3..4814 s of 4831 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=185775.886022 epoch=1796964740.571043220 written_utc=2026-12-11T04:52:21Z carried_from=$HOME/perf-work/results/vllm-hi2-aider-20261211/.kmsg_carry.txt

## Outcome (2026-12-11T06:13:23Z)
status: partial
reason: 1 of 3 stages ok: s1_speed12k=ok s2_aider_think=completed_with_errors s3_aider_off_official=completed_with_errors; kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
