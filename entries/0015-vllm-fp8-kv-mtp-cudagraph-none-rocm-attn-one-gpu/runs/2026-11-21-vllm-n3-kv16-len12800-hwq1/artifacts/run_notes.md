# Run vllm-n3-kv16-len12800-hwq1

- started: 2026-11-21T06:28:31Z  cap: 40 min (2 x 20 min estimate)  deadline: 2026-11-23T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=2, KVD=auto, intended attention backend ROCM_ATTN (auto-selected, no --attention-backend flag), cudagraph_mode=FULL_DECODE_ONLY, GPU_MAX_HW_QUEUES=1, recipe=none, max-model-len 12800, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold sample_t0 batch4_cold (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-21T06:29:51Z healthy after 79 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 
- configuration check right after the boot (docker_boot.log): PASS (engine config kv_cache_dtype=auto max_seq_len=12800 cudagraph_mode=FULL_DECODE_ONLY, every attention-backend selection line names ROCM_ATTN (1 line(s)), container GPU_MAX_HW_QUEUES=1)

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=83; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 11-21 06:45:41 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.47, Accepted throughput: 9.10 tokens/s, Drafted throughput: 12.40 tokens/s, Accepted: 91 tokens, Drafted: 124 tokens, Per-position acceptance rate: 0.823, 0.645, Avg Draft acceptance rate: 73.4%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=2678 accepted=1894
- result rows (cells/*/bench.jsonl): 8 rows, 0 with draft_n > 0 (batch4_cold 0/4; sample_t0 0/1; single12k_cold 0/3)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 29077]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 34 samples (31 healthy), coverage 4..1002 s of 1032 s, max gap 31 s
memory record: complete

## Configuration proof (assert_run.py over the complete server.log; full output in config_assert.txt)
- ASSERT=UNPROVEN
- ASSERT_REASON=the batch-of-four cell completed but four requests decoding together with the draft head active is not proven from the run's own logs: no 10-second stats interval qualifies: 0 tick(s) with Running >= 4, 0 of them with generation > 0 and no prompt tokens, 0 of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interva
- INTENT=kv:auto backend:ROCM_ATTN maxlen:12800 cgmode:FULL_DECODE_ONLY hwq:1 mtp:2
- ENGINE_CGMODE=FULL_DECODE_ONLY
- ENGINE_SPEC=SpeculativeConfig(method='mtp', model='/model', num_spec_tokens=2)
- CAPTURE_PROGRESS_LINES=20
- CAPTURE_SKIP_LINE=no
- CONTAINER_GPU_MAX_HW_QUEUES=1
- HSA_DUMP_QUEUE_IDS=none (recorded only; a failure dump names the hardware queue the failing dispatch was on)
- DRAFT_BACKEND_EVIDENCE=line names ROCM_ATTN (consistent)
- MAX_RUNNING_REQS=3
- BATCH4=UNPROVEN (no 10-second stats interval qualifies: 0 tick(s) with Running >= 4, 0 of them with generation > 0 and no prompt tokens, 0 of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interval (a decode window shorter than one stats interval cannot be resolved by 10-second stats))
- RES_ERR_CONTEXT=none
- ENGINE_KV_DTYPE=auto
- ENGINE_MAX_SEQ_LEN=12800
- ATTN_BACKENDS_SELECTED=ROCM_ATTN
- ATTN_SELECTION_LINES=1
- PIN_LINE=no
- FP8_VALIDATOR_LINE=no (corroboration only)
- STARTUP_CLASS=none
- KV_BLOCK_LINE: Setting attention block size to 800 tokens to ensure that attention page size is >= mamba page size.
- KV_BLOCK_LINE: Padding mamba page size by 0.88% to ensure that mamba page size and attention page size are exactly equal.
- KV_BLOCK_LINE: Available KV cache memory: 1.92 GiB
- KV_BLOCK_LINE: GPU KV cache size: 16,914 tokens, Maximum concurrency for 12,800 tokens per request: 1.32x
- KV_BLOCK_LINE: kv lcm block sizes 800

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=897412.085614 epoch=1795242278.261816868 written_utc=2026-11-21T06:28:31Z carried_from=$RESULTS_RETRY/.kmsg_carry.txt

## Outcome (2026-11-21T06:46:09Z)
status: failed
reason: CONFIG NOT PROVEN (UNPROVEN: the batch-of-four cell completed but four requests decoding together with the draft head active is not proven from the run's own logs: no 10-second stats interval qualifies: 0 tick(s) with Running >= 4, 0 of them with generation > 0 and no prompt tokens, 0 of those with a SpecDecoding line showing Drafted > 0, 0 of those with all four client streams emitting through the whole interval (a decode window shorter than one stats interval cannot be resolved by 10-second stats)); all 3 cells complete with valid rows: single12k_cold sample_t0 batch4_cold; kernel GPU events
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  sample_t0 ENGINE=vllm rc=0 seeds_done=[0] of [0]
  batch4_cold ENGINE=vllm rc=0 seeds_done=[0] of [0]
