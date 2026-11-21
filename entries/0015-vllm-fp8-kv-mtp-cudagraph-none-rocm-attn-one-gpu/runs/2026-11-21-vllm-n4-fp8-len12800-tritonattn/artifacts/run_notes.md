# Run vllm-n4-fp8-len12800-tritonattn

- started: 2026-11-21T06:46:10Z  cap: 50 min (2 x 25 min estimate)  deadline: 2026-11-23T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=2, KVD=fp8, intended attention backend TRITON_ATTN (explicit --attention-backend TRITON_ATTN), cudagraph_mode=FULL_DECODE_ONLY, GPU_MAX_HW_QUEUES=2, recipe=none, max-model-len 12800, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold sample_t0 batch4_cold (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-21T06:48:10Z healthy after 120 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 
- configuration check right after the boot (docker_boot.log): PASS (engine config kv_cache_dtype=fp8 max_seq_len=12800 cudagraph_mode=FULL_DECODE_ONLY, every attention-backend selection line names TRITON_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=19; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 11-21 06:52:27 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.64, Accepted throughput: 21.50 tokens/s, Drafted throughput: 26.20 tokens/s, Accepted: 215 tokens, Drafted: 262 tokens, Per-position acceptance rate: 0.916, 0.725, Avg Draft acceptance rate: 82.1%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=2592 accepted=1885
- result rows (cells/*/bench.jsonl): 8 rows, 0 with draft_n > 0 (batch4_cold 0/4; sample_t0 0/1; single12k_cold 0/3)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 27494]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 13 samples (9 healthy), coverage 3..366 s of 381 s, max gap 31 s
memory record: complete

## Configuration proof (assert_run.py over the complete server.log; full output in config_assert.txt)
- ASSERT=UNPROVEN
- ASSERT_REASON=the batch-of-four cell completed but four requests decoding together with the draft head active is not proven from the run's own logs: no 10-second stats interval qualifies: 0 tick(s) with Running >= 4, 0 of them with generation > 0 and no prompt tokens, 0 of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interva
- INTENT=kv:fp8 backend:TRITON_ATTN maxlen:12800 cgmode:FULL_DECODE_ONLY hwq:2 mtp:2
- ENGINE_CGMODE=FULL_DECODE_ONLY
- ENGINE_SPEC=SpeculativeConfig(method='mtp', model='/model', num_spec_tokens=2)
- CAPTURE_PROGRESS_LINES=23
- CAPTURE_SKIP_LINE=no
- CONTAINER_GPU_MAX_HW_QUEUES=2
- HSA_DUMP_QUEUE_IDS=none (recorded only; a failure dump names the hardware queue the failing dispatch was on)
- DRAFT_BACKEND_EVIDENCE=no 'not supported' line (INDIRECT evidence only: consistent with the draft head on TRITON_ATTN, which supports fused draft decode; a log that ends before the speculator is set up has no such line either)
- MAX_RUNNING_REQS=3
- BATCH4=UNPROVEN (no 10-second stats interval qualifies: 0 tick(s) with Running >= 4, 0 of them with generation > 0 and no prompt tokens, 0 of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interval (a decode window shorter than one stats interval cannot be resolved by 10-second stats))
- RES_ERR_CONTEXT=none
- ENGINE_KV_DTYPE=fp8
- ENGINE_MAX_SEQ_LEN=12800
- ATTN_BACKENDS_SELECTED=TRITON_ATTN
- ATTN_SELECTION_LINES=1
- PIN_LINE=no
- FP8_VALIDATOR_LINE=yes (fp8) (corroboration only)
- STARTUP_CLASS=none
- KV_BLOCK_LINE: Setting attention block size to 1600 tokens to ensure that attention page size is >= mamba page size.
- KV_BLOCK_LINE: Padding mamba page size by 0.88% to ensure that mamba page size and attention page size are exactly equal.
- KV_BLOCK_LINE: Available KV cache memory: 2.29 GiB
- KV_BLOCK_LINE: GPU KV cache size: 28,160 tokens, Maximum concurrency for 12,800 tokens per request: 2.20x
- KV_BLOCK_LINE: kv lcm block sizes 1600

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=897412.085614 epoch=1795243569.715818482 written_utc=2026-11-21T06:46:10Z carried_from=$RESULTS_RETRY/.kmsg_carry.txt

## Outcome (2026-11-21T06:52:57Z)
status: failed
reason: CONFIG NOT PROVEN (UNPROVEN: the batch-of-four cell completed but four requests decoding together with the draft head active is not proven from the run's own logs: no 10-second stats interval qualifies: 0 tick(s) with Running >= 4, 0 of them with generation > 0 and no prompt tokens, 0 of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interval (a decode window shorter than one stats interval cannot be resolved by 10-second stats)); all 3 cells complete with valid rows: single12k_cold sample_t0 batch4_cold; kernel GPU events
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  sample_t0 ENGINE=vllm rc=0 seeds_done=[0] of [0]
  batch4_cold ENGINE=vllm rc=0 seeds_done=[0] of [0]
