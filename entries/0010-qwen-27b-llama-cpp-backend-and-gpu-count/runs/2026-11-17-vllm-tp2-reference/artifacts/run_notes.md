# Run vllm-27b-tp2

- started: 2026-11-17T23:35:34Z  cap: 90 min (2 x 45 min estimate)  deadline: 2026-11-18T12:00:00Z
- config: vLLM container vllm-v031, image docker.io/blivioniag/vllm-rdna:v0.31.0-extras, model $MODEL_DIR_VLLM (GPTQ 4-bit), TP2, MTP=2, KVD=auto, port 8300, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt
- unknowns resolved at run time: container starts at all (docker_run.err, docker_boot.log), boot time (healthy.time), per-card VRAM (device_resolution.txt)

- healthy: 2026-11-17T23:37:35Z healthy after 120 s

## Outcome (2026-11-17T23:45:51Z)
status: ok
reason: all 5 cells complete with valid rows: single12k_cold single12k_warm single12k_exact_repeat x4_cold x4_warm
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  single12k_exact_repeat ENGINE=vllm rc=0 seeds_done=[3] of [3]
  x4_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  x4_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
