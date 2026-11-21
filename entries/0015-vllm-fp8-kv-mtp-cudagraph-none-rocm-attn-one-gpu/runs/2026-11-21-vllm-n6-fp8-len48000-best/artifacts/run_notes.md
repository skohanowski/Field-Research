# Run vllm-n6-fp8-len48000-best

- started: 2026-11-21T07:20:42Z  cap: 60 min (2 x 30 min estimate)  deadline: 2026-11-23T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=2, KVD=fp8, intended attention backend ROCM_ATTN (auto-selected, no --attention-backend flag), cudagraph_mode=NONE, GPU_MAX_HW_QUEUES=2, recipe=cgnone, max-model-len 48000, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold sample_t0 batch4_cold single40k_cold (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-21T07:22:48Z healthy after 125 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 
- configuration check right after the boot (docker_boot.log): PASS (engine config kv_cache_dtype=fp8 max_seq_len=48000 cudagraph_mode=NONE, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=124; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 11-21 07:50:36 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 1.67, Accepted throughput: 0.20 tokens/s, Drafted throughput: 0.60 tokens/s, Accepted: 2 tokens, Drafted: 6 tokens, Per-position acceptance rate: 0.333, 0.333, Avg Draft acceptance rate: 33.3%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=2904 accepted=2083
- result rows (cells/*/bench.jsonl): 9 rows, 0 with draft_n > 0 (batch4_cold 0/4; sample_t0 0/1; single12k_cold 0/3; single40k_cold 0/1)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 29550]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 60 samples (56 healthy), coverage 3..1789 s of 1801 s, max gap 31 s
memory record: complete

## Configuration proof (assert_run.py over the complete server.log; full output in config_assert.txt)
- ASSERT=PASS
- ASSERT_REASON=engine config kv_cache_dtype=fp8 max_seq_len=48000 cudagraph_mode=NONE, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2
- INTENT=kv:fp8 backend:ROCM_ATTN maxlen:48000 cgmode:NONE hwq:2 mtp:2
- ENGINE_CGMODE=NONE
- ENGINE_SPEC=SpeculativeConfig(method='mtp', model='/model', num_spec_tokens=2)
- CAPTURE_PROGRESS_LINES=0
- CAPTURE_SKIP_LINE=yes
- CONTAINER_GPU_MAX_HW_QUEUES=2
- HSA_DUMP_QUEUE_IDS=none (recorded only; a failure dump names the hardware queue the failing dispatch was on)
- DRAFT_BACKEND_EVIDENCE=line names ROCM_ATTN (consistent)
- MAX_RUNNING_REQS=4
- BATCH4=PROVEN (stats tick 11-21 07:36:36 (10 s interval): Running: 4 reqs, generation 16.5 tokens/s, prompt 0.0 tokens/s, SpecDecoding Drafted: 136 tokens; the four client streams emitted 18/18/18/18 chunks in it; 9 qualifying tick(s). Not shown: the launch shape of the draft head)
- RES_ERR_CONTEXT=none
- ENGINE_KV_DTYPE=fp8
- ENGINE_MAX_SEQ_LEN=48000
- ATTN_BACKENDS_SELECTED=ROCM_ATTN
- ATTN_SELECTION_LINES=1
- PIN_LINE=no
- FP8_VALIDATOR_LINE=yes (fp8) (corroboration only)
- STARTUP_CLASS=none
- KV_BLOCK_LINE: Setting attention block size to 1600 tokens to ensure that attention page size is >= mamba page size.
- KV_BLOCK_LINE: Padding mamba page size by 0.88% to ensure that mamba page size and attention page size are exactly equal.
- KV_BLOCK_LINE: Available KV cache memory: 5.12 GiB
- KV_BLOCK_LINE: GPU KV cache size: 112,000 tokens, Maximum concurrency for 48,000 tokens per request: 2.33x
- KV_BLOCK_LINE: kv lcm block sizes 1600

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=897412.085614 epoch=1795245642.620565987 written_utc=2026-11-21T07:20:43Z carried_from=$RESULTS_RETRY/.kmsg_carry.txt

## Outcome (2026-11-21T07:51:12Z)
status: ok
reason: all 4 cells complete with valid rows: single12k_cold sample_t0 batch4_cold single40k_cold; config proven from the server log: engine config kv_cache_dtype=fp8 max_seq_len=48000 cudagraph_mode=NONE, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=2; MTP verified from the log: drafted=2904 accepted=2083; kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  sample_t0 ENGINE=vllm rc=0 seeds_done=[0] of [0]
  batch4_cold ENGINE=vllm rc=0 seeds_done=[0] of [0]
  single40k_cold ENGINE=vllm rc=0 seeds_done=[0] of [0]
