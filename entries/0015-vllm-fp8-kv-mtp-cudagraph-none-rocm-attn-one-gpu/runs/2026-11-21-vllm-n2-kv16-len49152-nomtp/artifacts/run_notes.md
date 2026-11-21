# Run vllm-n2-kv16-len49152-nomtp

- started: 2026-11-21T06:13:30Z  cap: 30 min (2 x 15 min estimate)  deadline: 2026-11-23T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=0, KVD=auto, intended attention backend ROCM_ATTN (auto-selected, no --attention-backend flag), cudagraph_mode=FULL_DECODE_ONLY, GPU_MAX_HW_QUEUES=2, recipe=none, max-model-len 49152, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold sample_t0 (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-21T06:16:42Z healthy after 191 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 
- configuration check right after the boot (docker_boot.log): PASS (engine config kv_cache_dtype=auto max_seq_len=49152 cudagraph_mode=FULL_DECODE_ONLY, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=0; 'SpecDecoding metrics' lines=0; error lines (Traceback / EngineCore failed)=0
- MTP removed on purpose (run P3c): engine config lines with speculative_config=None=1, with a SpeculativeConfig=0
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 4 rows, 0 with draft_n > 0 (sample_t0 0/1; single12k_cold 0/3)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 29709]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 22 samples (15 healthy), coverage 3..639 s of 642 s, max gap 31 s
memory record: complete

## Configuration proof (assert_run.py over the complete server.log; full output in config_assert.txt)
- ASSERT=PASS
- ASSERT_REASON=engine config kv_cache_dtype=auto max_seq_len=49152 cudagraph_mode=FULL_DECODE_ONLY, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2
- INTENT=kv:auto backend:ROCM_ATTN maxlen:49152 cgmode:FULL_DECODE_ONLY hwq:2 mtp:0
- ENGINE_CGMODE=FULL_DECODE_ONLY
- ENGINE_SPEC=None
- CAPTURE_PROGRESS_LINES=9
- CAPTURE_SKIP_LINE=no
- CONTAINER_GPU_MAX_HW_QUEUES=2
- HSA_DUMP_QUEUE_IDS=none (recorded only; a failure dump names the hardware queue the failing dispatch was on)
- DRAFT_BACKEND_EVIDENCE=not applicable (MTP off)
- MAX_RUNNING_REQS=1
- BATCH4=not required (the cell did not complete)
- RES_ERR_CONTEXT=none
- ENGINE_KV_DTYPE=auto
- ENGINE_MAX_SEQ_LEN=49152
- ATTN_BACKENDS_SELECTED=ROCM_ATTN
- ATTN_SELECTION_LINES=1
- PIN_LINE=no
- FP8_VALIDATOR_LINE=no (corroboration only)
- STARTUP_CLASS=none
- KV_BLOCK_LINE: Setting attention block size to 784 tokens to ensure that attention page size is >= mamba page size.
- KV_BLOCK_LINE: Padding mamba page size by 0.13% to ensure that mamba page size and attention page size are exactly equal.
- KV_BLOCK_LINE: Available KV cache memory: 4.65 GiB
- KV_BLOCK_LINE: GPU KV cache size: 69,097 tokens, Maximum concurrency for 49,152 tokens per request: 1.41x
- KV_BLOCK_LINE: kv lcm block sizes 784

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=897412.085614 epoch=1795241610.016876537 written_utc=2026-11-21T06:13:30Z carried_from=$RESULTS_RETRY/.kmsg_carry.txt

## Outcome (2026-11-21T06:24:38Z)
status: ok
reason: all 2 cells complete with valid rows: single12k_cold sample_t0; config proven from the server log: engine config kv_cache_dtype=auto max_seq_len=49152 cudagraph_mode=FULL_DECODE_ONLY, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2; MTP absent verified from the log (speculative_config=None); kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  sample_t0 ENGINE=vllm rc=0 seeds_done=[0] of [0]
