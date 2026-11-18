# Run fn-vulkan-mtp

- started: 2026-11-18T12:46:40Z  cap: 96 min (2 x 48 min estimate)  deadline: 2026-11-18T18:29:13Z
- config: backend=vulkan gpus=2 mtp=on sdma=default alias=local-flash-next-iq3-vulkan model=$MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf (key fn)
- planned cells: warmup single12k_cold single12k_warm x4_cold x4_warm interference_2x40k
- GPU performance level is left as found; the value is in env_capture.txt
- unknowns resolved at run time and where they are recorded: Vulkan/HIP device index vs card -> vk_devices.txt, invariants.txt, device_resolution.txt (VRAM growth per card); MTP active -> device_resolution.txt + server.log; fit/OOM -> server.log, status

- healthy: 2026-11-18T12:47:53Z healthy after 72.5 s; device resolution: model_loaded_on = GPU0,GPU1 expected = 2 GPU(s); MATCH 

## What the server log and the result rows show (counts, not the request)
- flags requested: spec=draft-mtp, -md $HEAD_DIR/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf
- server.log: 'adding speculative implementation draft-mtp' lines=1; 'loading draft model <sidecar>' lines=1; 'speculative decoding context initialized' lines=1; MTP error lines (failed to create MTP context / failed to load draft model / no MTP layers / loading error)=0; any speculative/draft init line=3
- MTP draft context created (derived: sidecar loaded AND context initialized AND draft-mtp added AND no error line): yes
- layer offload lines in server.log: load_tensors: offloaded 49/49 layers to GPU;load_tensors: offloaded 50/50 layers to GPU;; lines with offloaded < total=0 (a record only; no effect on the status)
- buffers in server.log (model/KV/compute per device, the memory the run actually used): load_tensors:      Vulkan0 model buffer size = 25734.63 MiB;load_tensors:      Vulkan1 model buffer size = 26043.97 MiB;load_tensors:  Vulkan_Host model buffer size =   497.32 MiB;load_tensors:   CPU_Mapped model buffer size = 27465.95 MiB;llama_kv_cache:    Vulkan0 KV buffer size =  1224.00 MiB;llama_kv_cache:    Vulkan1 KV buffer size =  1224.00 MiB;llama_kv_cache:    Vulkan0 KV buffer size =   306.00 MiB;llama_kv_cache:    Vulkan1 KV buffer size =   306.00 MiB;sched_reserve:    Vulkan0 compute buffer size =   987.97 MiB;sched_reserve:    Vulkan1 compute buffer size =  1205.93 MiB;sched_reserve: Vulkan_Host compute buffer size =   506.33 MiB;load_tensors:      Vulkan1 model buffer size =  2305.68 MiB;load_tensors:  Vulkan_Host model buffer size =   341.02 MiB;llama_kv_cache:    Vulkan1 KV buffer size =   384.00 MiB;llama_kv_cache:    Vulkan1 KV buffer size =    96.00 MiB;sched_reserve:    Vulkan1 compute buffer size =  1019.83 MiB;sched_reserve: Vulkan_Host compute buffer size =   566.03 MiB;sched_reserve:    Vulkan1 compute buffer size =  1019.83 MiB;sched_reserve: Vulkan_Host compute buffer size =   566.03 MiB;sched_reserve:    Vulkan0 compute buffer size =   987.97 MiB;sched_reserve:    Vulkan1 compute buffer size =  1205.93 MiB;sched_reserve: Vulkan_Host compute buffer size =   506.33 MiB;
- host (pinned system memory) buffers logged by the server, summed: 0 MiB (a record for reading the GTT figures below; not a rule; the base runs show what the target model alone pins)
- last server statistics line: 17.32.095.591 I spec common_specu: statistics        draft-mtp: #calls(b,g,a) =   16   1492   2307, #gen drafts =   2307, #acc drafts =  1886, #gen tokens =   6912, #acc tokens =  4270, #mean acc len = 2.85, #acc rate/pos = (0.818, 0.595, 0.439), dur(b,g,a) = 0.179, 142707.730, 9.715 ms
- result rows (cells/*/bench.jsonl): 19 rows, 15 with draft_n > 0, drafted tokens sum=6900, accepted tokens sum=4259 (single12k_cold 3/3; single12k_warm 4/4; x4_cold 8/12)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status; compare with the same-night base run of the same backend)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[29405, 30234]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[2154, 4238]
- sampler: 36 samples (33 healthy), coverage 2..1055 s of 1066 s, max gap 31 s
memory record: complete

## Outcome (2026-11-18T13:04:27Z)
status: failed
reason: cell x4_cold rc=5 (per-conc medians across runs: conc=4: agg n/a t/s, med decode n/a t/s, TTFT p50 n/a s); cells complete: single12k_cold single12k_warm; STOP FAILED rc=2 (pid 2759413 is not a llama-server; refusing to kill) -- night aborted
cells:
  single12k_cold ENGINE=llama rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=llama rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  x4_cold ENGINE=llama rc=5 seeds_done=[0 1] of [0 1 2]
