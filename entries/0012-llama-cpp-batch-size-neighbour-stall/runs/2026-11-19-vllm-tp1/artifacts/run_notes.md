# Run vllm-tp1

- started: 2026-11-19T00:13:01Z  cap: 100 min (2 x 50 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 on GPU1 (PCI 02:00.0), MTP=2, KVD=auto, max-model-len 131072, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt


## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=0; error lines (Traceback / EngineCore failed)=5
- MTP created (derived from the log lines above): no
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 28169]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 21 samples (0 healthy), coverage 3..609 s of 621 s, max gap 31 s
memory record: incomplete (21 samples but none taken while the server was healthy)

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=873730.663611 epoch=1795047181.419893266 written_utc=2026-11-19T00:13:01Z carried_from=$RESULTS_NIGHT1/.kmsg_carry.txt

## Outcome (2026-11-19T00:23:46Z)
status: failed
reason: DOES NOT FIT at max-model-len 131072: (EngineCore pid=67) ERROR 11-19 00:23:16 [core.py:1472] ValueError: To serve at least one request with the model's max seq len (131072), (9.13 GiB KV cache is needed, which is larger than the available KV cache memory (1.58 GiB). Based on the available memory, the estimated maximum model length is 1; container died or run aborted during boot (poll exit 1): ValueError: To serve at least one request with the model's max seq len (131072), (9.13 GiB KV cache is needed, which is larger than the available KV cache memory (1.58 GiB). Based on the available memory
