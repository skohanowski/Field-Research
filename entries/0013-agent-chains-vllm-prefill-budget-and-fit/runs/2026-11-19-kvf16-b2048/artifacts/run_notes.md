# Run kvf16-b2048

- started: 2026-11-19T05:11:07Z  cap: 60 min (2 x 30 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: llama.cpp HIP (llama.cpp-quality, sha256 pinned) GPU1 mtp=3 -np 4 -c 196608 -b 2048 -ub 512 -ctk/-ctv f16 alias=local-qwen-27b model=$MODEL_DIR/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf
- planned cells: warmup single12k_cold single12k_warm x4_warm interference_2x40k
- GPU performance level is left as found; the value is in env_capture.txt


## What the server log and the result rows show (counts, not the request)
- server.log: 'adding speculative implementation draft-mtp' lines=0; 'creating MTP draft context' lines=0; 'speculative decoding context initialized' lines=0; MTP error lines=1
- MTP created (derived from the log lines above): no
- last server statistics line: none
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=0 accepted=0
- result rows (cells/*/bench.jsonl): 0 rows, 0 with draft_n > 0 (no rows)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 16]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[16, 12]
- sampler: 1 samples (0 healthy), coverage 2..2 s of 12 s, max gap 0 s
memory record: incomplete (1 samples but none taken while the server was healthy)

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=892242.414370 epoch=1795064458.173296841 written_utc=2026-11-19T05:11:07Z carried_from=$RESULTS_NIGHT2/.kmsg_carry.txt

## Outcome (2026-11-19T05:11:41Z)
status: failed
reason: DOES NOT FIT (allocation failure in the server log: 0.08.188.698 E ggml_backend_cuda_buffer_type_alloc_buffer: allocating 2394.00 MiB on device 0: cudaMalloc failed: out of memory); server died during load (wait exit 14): 0.08.198.528 E srv load_model: failed to create_context with model '$MODEL_DIR/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf' 0.08.198.531 I srv operator(): operator(): cleaning up before exit... 0.08.200.611 E srv server_run_i: exiting due to model loading error; kernel GPU events: none
