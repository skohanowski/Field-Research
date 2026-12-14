# Run vllm-27b-gptq-tp2-newimage

- started: 2026-12-10T19:46:01Z  cap: 60 min (2 x 30 min estimate)  deadline: 2026-12-11T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:2fad6139c2ea9e9e4538adc73fcd673bc9d314326ffff2bf4487503662dd8012, model <models>/vllm/Qwen3.8-27B-GPTQ-4bit, arm vllm-27b-gptq-tp2-newimage, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 131072, max-num-batched-tokens 8192, port 8401, alias local-qwen-3.8-27b
- planned cells: warmup single12k_cold single12k_warm x4_cold x4_warm (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-10T19:49:17Z healthy after 196 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=28; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-10 19:55:34 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.37, Accepted throughput: 59.60 tokens/s, Drafted throughput: 87.19 tokens/s, Accepted: 596 tokens, Drafted: 872 tokens, Per-position acceptance rate: 0.807, 0.560, Avg Draft acceptance rate: 68.3%
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=11122 accepted=7679
- result rows (cells/*/bench.jsonl): 35 rows, 0 with draft_n > 0 (single12k_cold 0/3; single12k_warm 0/4; x4_cold 0/12; x4_warm 0/16)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[30234, 30234]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 19 samples (12 healthy), coverage 4..548 s of 575 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=167574.240236 epoch=1796931961.156175948 written_utc=2026-12-10T19:46:01Z

## Outcome (2026-12-10T19:56:05Z)
status: ok
reason: all 4 cells complete with valid rows: single12k_cold single12k_warm x4_cold x4_warm; MTP verified from the log: drafted=11122 accepted=7679; kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  x4_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  x4_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
