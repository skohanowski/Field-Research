# Run vllm-r5-fp8-len49152-nomtp

- started: 2026-11-20T00:02:39Z  cap: 70 min (2 x 35 min estimate)  deadline: 2026-11-20T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=0, KVD=fp8 (intended attention backend ROCM_ATTN, auto-selected, no --attention-backend flag), max-model-len 49152, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold sample_t0 interference_2x40k (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-20T00:05:56Z healthy after 196 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 
- configuration check right after the boot (docker_boot.log): PASS (engine config kv_cache_dtype=fp8 max_seq_len=49152 and every attention-backend selection line names ROCM_ATTN (1 line(s)))

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=0; 'SpecDecoding metrics' lines=0; error lines (Traceback / EngineCore failed)=0
- MTP removed on purpose (run P3c): engine config lines with speculative_config=None=1, with a SpeculativeConfig=0
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 4 rows, 0 with draft_n > 0 (interference_2x40k 0/0; sample_t0 0/1; single12k_cold 0/3)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 29703]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 72 samples (65 healthy), coverage 3..2151 s of 2162 s, max gap 31 s
memory record: complete

## Configuration proof (assert_run.py over the complete server.log; full output in config_assert.txt)
- ASSERT=PASS
- ASSERT_REASON=engine config kv_cache_dtype=fp8 max_seq_len=49152 and every attention-backend selection line names ROCM_ATTN (1 line(s))
- INTENT=kv:fp8 backend:ROCM_ATTN maxlen:49152
- ENGINE_KV_DTYPE=fp8
- ENGINE_MAX_SEQ_LEN=49152
- ATTN_BACKENDS_SELECTED=ROCM_ATTN
- ATTN_SELECTION_LINES=1
- PIN_LINE=no
- FP8_VALIDATOR_LINE=yes (fp8) (corroboration only)
- STARTUP_CLASS=none
- KV_BLOCK_LINE: Setting attention block size to 1568 tokens to ensure that attention page size is >= mamba page size.
- KV_BLOCK_LINE: Padding mamba page size by 0.13% to ensure that mamba page size and attention page size are exactly equal.
- KV_BLOCK_LINE: Available KV cache memory: 4.65 GiB
- KV_BLOCK_LINE: GPU KV cache size: 125,466 tokens, Maximum concurrency for 49,152 tokens per request: 2.55x
- KV_BLOCK_LINE: kv lcm block sizes 1568

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=897412.085614 epoch=1795132273.168779481 written_utc=2026-11-20T00:02:39Z carried_from=$RESULTS_NIGHT3/.kmsg_carry.txt

## Outcome (2026-11-20T00:39:09Z)
status: partial
reason: cell interference_2x40k rc=124 (seed0 rc=124 mode=cold body chars=148148 est/real tokens=39999 (tpc=0.27)); cells complete: single12k_cold sample_t0; 2 cell(s) completed with valid rows before the stop; config proven from the server log: engine config kv_cache_dtype=fp8 max_seq_len=49152 and every attention-backend selection line names ROCM_ATTN (1 line(s)); kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  sample_t0 ENGINE=vllm rc=0 seeds_done=[0] of [0]
  interference_2x40k ENGINE=vllm rc=124 seeds_done=[] of [0 1]
