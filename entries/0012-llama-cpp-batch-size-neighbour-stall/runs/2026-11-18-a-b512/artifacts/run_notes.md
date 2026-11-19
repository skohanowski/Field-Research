# Run a-b512

- started: 2026-11-18T23:20:00Z  cap: 60 min (2 x 30 min estimate)  deadline: 2026-11-19T12:00:00Z
- config: llama.cpp HIP (llama.cpp-quality, sha256 pinned) GPU1 mtp=3 -np 4 -c 196608 -b 512 -ub 512 alias=local-qwen-27b model=$MODEL_DIR/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf
- planned cells: warmup single12k_cold single12k_warm x4_warm interference_2x40k
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-11-18T23:20:13Z healthy after 12.1 s; model_loaded_on = GPU1 DEVICE_CHECK=OK 

## What the server log and the result rows show (counts, not the request)
- server.log: 'adding speculative implementation draft-mtp' lines=1; 'creating MTP draft context' lines=1; 'speculative decoding context initialized' lines=1; MTP error lines=0
- MTP created (derived from the log lines above): yes
- last server statistics line: 16.11.435.988 I spec common_specu: statistics        draft-mtp: #calls(b,g,a) =   28   2377   4178, #gen drafts =   4178, #acc drafts =  3294, #gen tokens =  12522, #acc tokens =  7277, #mean acc len = 2.74, #acc rate/pos = (0.788, 0.561, 0.393), dur(b,g,a) = 0.289, 42021.116, 9.661 ms
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=12522 accepted=7277
- result rows (cells/*/bench.jsonl): 27 rows, 27 with draft_n > 0 (interference_2x40k 4/4; single12k_cold 3/3; single12k_warm 4/4; x4_warm 16/16)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[16, 27281]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[18, 12]
- sampler: 33 samples (32 healthy), coverage 2..969 s of 972 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=873730.663611 epoch=1795044000.464785740 written_utc=2026-11-18T23:20:00Z carried_from=$RESULTS_NIGHT1/.kmsg_carry.txt

## Outcome (2026-11-18T23:36:35Z)
status: ok
reason: all 4 cells complete with valid rows: single12k_cold single12k_warm x4_warm interference_2x40k; MTP verified from the log: drafted=12522 accepted=7277; kernel GPU events: none
cells:
  single12k_cold ENGINE=llama rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=llama rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  x4_warm ENGINE=llama rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  interference_2x40k ENGINE=llama rc=0 seeds_done=[0 1] of [0 1]
