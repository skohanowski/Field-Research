# Run vllm-qwen4-hi2v5-tp2-aider

- started: 2026-12-11T22:06:06Z  cap: 165 min (arm cap: legacy labels 2 x 80 min estimate; stage labels load allowance + the stage caps; expected 80 min)  deadline: 2026-12-14T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:71fbd0e0d14a3d748d163f2f9802dd7b17f575e899d26467216697c242d14c88, model <models>/vllm/Qwen4-35B-A3B-HI2-4bpw, arm vllm-qwen4-hi2v5-tp2-aider, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 65536, max-num-batched-tokens 4096, port 8401, alias qwen4-35b-hi2
- planned stages: s1_aider_think07_q4 (speed cells: warmup then the cells of the stage, --vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp; aider stages: see stages/<stage>/); arm cap = load allowance + stage caps
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-11T22:09:08Z healthy after 181 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 
- stage s1_aider_think07_q4: failed (aborted by the watchdog (guard), aider rc 137; passed_within_2_tries_of_60: 10 of 60 (test_cases 18) first_try_passes: 5 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 1 wall 1127s)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=112; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-11 22:27:45 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.32, Accepted throughput: 135.40 tokens/s, Drafted throughput: 204.60 tokens/s, Accepted: 1354 tokens, Drafted: 2046 tokens, Per-position acceptance rate: 0.841, 0.483, Avg Draft acceptance rate: 66
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=263702 accepted=176297
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[30467, 30469]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 43 samples (37 healthy), coverage 3..1275 s of 1335 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=261082.440319 epoch=1797026765.658750658 written_utc=2026-12-11T22:06:06Z carried_from=$HOME/perf-work/results/think07-aider-20261212/.kmsg_carry.txt

## Outcome (2026-12-11T22:28:44Z)
status: failed
reason: watchdog guard: guard failed rc=1: guard mem=5G margin=36.0C 22:27:46 dmesg=ok ABORT; aborted by the watchdog (guard), aider rc 137; passed_within_2_tries_of_60: 10 of 60 (test_cases 18) first_try_passes: 5 of 60 wire_timeout_attempts: 0 error_outputs_not_context_window: 1 wall 1127s; kernel GPU events: none
