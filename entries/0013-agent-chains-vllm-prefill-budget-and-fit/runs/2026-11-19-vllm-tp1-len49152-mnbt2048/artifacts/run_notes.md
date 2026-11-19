# Run vllm-tp1-len49152-mnbt2048

- started: 2026-11-19T04:41:05Z  cap: 40 min (2 x 20 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=2, KVD=auto, max-model-len 49152, max-num-batched-tokens 2048, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt


## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=0; error lines (Traceback / EngineCore failed)=5
- MTP created (derived from the log lines above): no
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 21769]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 3 samples (0 healthy), coverage 3..64 s of 95 s, max gap 31 s
memory record: incomplete (3 samples but none taken while the server was healthy)

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=892242.414370 epoch=1795062640.771994664 written_utc=2026-11-19T04:41:05Z carried_from=$RESULTS_NIGHT2/.kmsg_carry.txt

## Outcome (2026-11-19T04:43:04Z)
status: failed
reason: DOES NOT FIT at max-model-len 49152: (EngineCore pid=67) ERROR 11-19 04:42:35 [core.py:1472] ValueError: To serve at least one request with the model's max seq len (49152), (3.84 GiB KV cache is needed, which is larger than the available KV cache memory (2.2 GiB). Based on the available memory, the estimated maximum model length is 240; container died or run aborted during boot (poll exit 1): ValueError: To serve at least one request with the model's max seq len (49152), (3.84 GiB KV cache is needed, which is larger than the available KV cache memory (2.2 GiB). Based on the available memory, t
