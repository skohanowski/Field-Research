# Run v27-2gpu

- started: 2026-11-17T22:35:48Z  cap: 100 min (2 x 50 min estimate)  deadline: 2026-11-18T12:00:00Z
- config: backend=vulkan gpus=2 mtp=on sdma=default alias=local-qwen-27b-vulkan-2gpu model=$MODEL_DIR/Qwen3.8-27B-UD-Q4_K_XL.gguf (key 27b)
- planned cells: warmup single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k
- GPU performance level is left as found; the value is in env_capture.txt
- unknowns resolved at run time and where they are recorded: Vulkan/HIP device index vs card -> vk_devices.txt, invariants.txt, device_resolution.txt (VRAM growth per card); MTP active -> device_resolution.txt + server.log; fit/OOM -> server.log, status

- healthy: 2026-11-17T22:36:01Z healthy after 12.1 s; device resolution: model_loaded_on = GPU0,GPU1 expected = 2 GPU(s); MATCH 

mtp evidence (server.log): 1 init line(s), 1 'creating MTP draft context' line(s); this llama.cpp build has no 'draft-mtp: statistics' log line (checked with strings on libllama-common.so and libllama-server-impl.so of both builds), so drafted-token evidence is only draft_n > 0 in the result rows (see below for 27B-fn runs)

## Outcome (2026-11-17T23:11:26Z)
status: ok
reason: all 6 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm interference_2x40k
cells:
  single12k_cold ENGINE=llama rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=llama rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  single12k_exact_repeat ENGINE=llama rc=0 seeds_done=[3] of [3]
  x4_cold ENGINE=llama rc=0 seeds_done=[0 1 2] of [0 1 2]
  x4_warm ENGINE=llama rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  interference_2x40k ENGINE=llama rc=0 seeds_done=[0 1] of [0 1]
