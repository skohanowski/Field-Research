# Run vllm-tp1-len12800

- started: 2026-11-19T04:26:05Z  cap: 40 min (2 x 20 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=2, KVD=auto, max-model-len 12800, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-19T04:28:00Z healthy after 115 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=7; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 11-19 04:30:09 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.47, Accepted throughput: 5.23 tokens/s, Drafted throughput: 7.13 tokens/s, Accepted: 157 tokens, Drafted: 214 tokens, Per-position acceptance rate: 0.850, 0.617, Avg Draft acceptance rate: 73.4%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=992 accepted=687
- result rows (cells/*/bench.jsonl): 3 rows, 0 with draft_n > 0 (single12k_cold 0/3)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 27448]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 9 samples (5 healthy), coverage 3..245 s of 250 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=892242.414370 epoch=1795062044.808100837 written_utc=2026-11-19T04:26:05Z carried_from=$RESULTS_NIGHT2/.kmsg_carry.txt

## Outcome (2026-11-19T04:30:41Z)
status: ok
reason: all 1 cells complete with valid rows: single12k_cold; MTP verified from the log: drafted=992 accepted=687; kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
