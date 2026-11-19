# Run ch-b512

- started: 2026-11-19T03:25:25Z  cap: 70 min (2 x 35 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: llama.cpp HIP (llama.cpp-quality, sha256 pinned) GPU1 mtp=3 -np 4 -c 196608 -b 512 -ub 512 -ctk/-ctv q8_0 alias=local-qwen-27b model=$MODEL_DIR/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf
- planned cells: warmup agentic_chains
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-19T03:25:38Z healthy after 12.1 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 

## What the server log and the result rows show (counts, not the request)
- server.log: 'adding speculative implementation draft-mtp' lines=1; 'creating MTP draft context' lines=1; 'speculative decoding context initialized' lines=1; MTP error lines=0
- MTP created (derived from the log lines above): yes
- last server statistics line: 30.14.335.783 I spec common_specu: statistics        draft-mtp: #calls(b,g,a) =   97   5327  14868, #gen drafts =  14868, #acc drafts = 12589, #gen tokens =  44565, #acc tokens = 30524, #mean acc len = 3.05, #acc rate/pos = (0.847, 0.675, 0.531), dur(b,g,a) = 0.926, 115763.626, 35.954 ms
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=44565 accepted=30524
- result rows (cells/*/bench.jsonl): 96 rows, 96 with draft_n > 0 (agentic_chains 96/96)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 27481]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[18, 12]
- sampler: 60 samples (59 healthy), coverage 2..1785 s of 1815 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=887701.943832 epoch=1795058725.508601650 written_utc=2026-11-19T03:25:25Z carried_from=$RESULTS_NIGHT2/.kmsg_carry.txt

## Outcome (2026-11-19T03:56:03Z)
status: ok
reason: all 1 cells complete with valid rows: agentic_chains; MTP verified from the log: drafted=44565 accepted=30524; kernel GPU events: none
cells:
  agentic_chains ENGINE=llama rc=0 seeds_done=[0 1] of [0 1]
