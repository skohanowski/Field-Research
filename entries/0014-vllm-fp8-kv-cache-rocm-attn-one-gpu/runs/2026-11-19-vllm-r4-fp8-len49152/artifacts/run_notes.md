# Run vllm-r4-fp8-len49152

- started: 2026-11-19T23:47:38Z  cap: 70 min (2 x 35 min estimate)  deadline: 2026-11-20T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $VLLM_MODEL_DIR/Qwen3.8-27B-GPTQ-4bit (GPTQ 4-bit), TP1 GPU1 (expected growth on GPU index 1), MTP=2, KVD=fp8 (intended attention backend ROCM_ATTN, auto-selected, no --attention-backend flag), max-model-len 49152, max-num-batched-tokens 8192, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold sample_t0 interference_2x40k (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt


## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=0; error lines (Traceback / EngineCore failed)=15
- MTP created (derived from the log lines above): no
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 24937]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[22, 12]
- sampler: 7 samples (0 healthy), coverage 3..185 s of 191 s, max gap 31 s
memory record: incomplete (7 samples but none taken while the server was healthy)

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
- STARTUP_CLASS=other_error
- KV_BLOCK_LINE: Setting attention block size to 1600 tokens to ensure that attention page size is >= mamba page size.
- KV_BLOCK_LINE: Padding mamba page size by 0.88% to ensure that mamba page size and attention page size are exactly equal.

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=897412.085614 epoch=1795131291.869791819 written_utc=2026-11-19T23:47:38Z carried_from=$RESULTS_NIGHT3/.kmsg_carry.txt

## Outcome (2026-11-19T23:51:13Z)
status: failed
reason: container died or run aborted during boot (poll exit 1): frame #0: c10::Error::Error(c10::SourceLocation, std::__cxx11::basic_string<char, std::char_traits<char>, std::allocator<char> >) + 0x9d (0x7fafd72c5fad in /usr/local/lib/python3.12/dist-packages/torch/lib/libc10.so) raise RuntimeError( RuntimeError: Engine core initialization failed. See root cause above. Failed core proc(s): {}; config proven from the server log: engine config kv_cache_dtype=fp8 max_seq_len=49152 and every attention-backend selection line names ROCM_ATTN (1 line(s)); kernel GPU events: none
