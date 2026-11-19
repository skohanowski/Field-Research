# Run vllm-tp2-mnbt8192

- started: 2026-11-19T03:56:03Z  cap: 40 min (2 x 20 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 131072, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup interference_2x40k (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-19T03:57:59Z healthy after 115 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=24; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 11-19 04:04:54 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.31, Accepted throughput: 29.00 tokens/s, Drafted throughput: 44.20 tokens/s, Accepted: 290 tokens, Drafted: 442 tokens, Per-position acceptance rate: 0.715, 0.597, Avg Draft acceptance rate: 65.6%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=5104 accepted=3406
- result rows (cells/*/bench.jsonl): 4 rows, 0 with draft_n > 0 (interference_2x40k 0/4)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[29386, 29386]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[29, 12]
- sampler: 18 samples (14 healthy), coverage 3..518 s of 532 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=887701.943832 epoch=1795060563.298221966 written_utc=2026-11-19T03:56:03Z carried_from=$RESULTS_NIGHT2/.kmsg_carry.txt

## Outcome (2026-11-19T04:05:23Z)
status: ok
reason: all 1 cells complete with valid rows: interference_2x40k; MTP verified from the log: drafted=5104 accepted=3406; kernel GPU events: none
cells:
  interference_2x40k ENGINE=vllm rc=0 seeds_done=[0 1] of [0 1]
