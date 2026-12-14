# Run vllm-qwen4-awq-tp2

- started: 2026-12-10T20:16:01Z  cap: 60 min (2 x 30 min estimate)  deadline: 2026-12-11T13:00:00Z
- config: vLLM container vllm-v031, image ghcr.io/opengfx1030/vllm-rdna@sha256:2fad6139c2ea9e9e4538adc73fcd673bc9d314326ffff2bf4487503662dd8012, model <models>/vllm/Qwen4-35B-A3B-W4A16-FP8PLE, arm vllm-qwen4-awq-tp2, TP2 GPU0+GPU1 (expected growth on GPU index 0,1), MTP=2, KVD=auto, max-model-len 65536, max-num-batched-tokens 4096, port 8401, alias qwen4-35b-w4a16
- planned cells: warmup single12k_cold single12k_warm x4_cold x4_warm (--vllm --tokens-per-char 0.27: prompt sizes come from tokens-per-char, so prompt_n differs slightly from llama.cpp)
- GPU performance level is left as found; the value is in env_capture.txt

- healthy: 2026-12-10T20:19:33Z healthy after 211 s; model_loaded_on = GPU0,GPU1 DEVICE_CHECK=OK 

## What the server log and the result rows show (counts, not the request)
- server.log: engine config lines with speculative method mtp=1; 'SpecDecoding metrics' lines=12; error lines (Traceback / EngineCore failed)=0
- MTP created (derived from the log lines above): yes
- last server statistics line: (APIServer pid=1) INFO 12-10 20:21:28 [metrics.py:120] SpecDecoding metrics: Mean acceptance length: 2.26, Accepted throughput: 138.39 tokens/s, Drafted throughput: 218.99 tokens/s, Accepted: 1384 tokens, Drafted: 2190 tokens, Per-position acceptance rate: 0.805, 0.458, Avg Draft acceptance rate: 63
- drafted / accepted tokens from the server log (llama: last cumulative statistics line; vLLM: sum of the SpecDecoding lines, includes warm-up and primer requests): drafted=10924 accepted=7034
- result rows (cells/*/bench.jsonl): 35 rows, 0 with draft_n > 0 (single12k_cold 0/3; single12k_warm 0/4; x4_cold 0/12; x4_warm 0/16)

## Memory record (amdgpu sysfs mem_info_vram_used / mem_info_gtt_used per card, MiB, PCI order; read before launch and every 30 s; no pass/fail rule, no effect on the status)
- VRAM used: pre-start MiB per card=[16, 16]; peak MiB per card=[30149, 30149]
- GTT used: pre-start MiB per card=[12, 12]; peak MiB per card=[24, 12]
- sampler: 11 samples (4 healthy), coverage 3..306 s of 335 s, max gap 31 s
memory record: complete

## Kernel GPU events (kernel_events.txt: ring timeouts, resets, wedged, device lost; wall time from journald is APPROXIMATE)
- 0
0 event line(s); baseline dmesg_ts=167574.240236 epoch=1796933002.572997480 written_utc=2026-12-10T20:16:01Z carried_from=$HOME/perf-work/results/vllm-factors-20261210-night-now/.kmsg_carry.txt

## Outcome (2026-12-10T20:22:07Z)
status: ok
reason: all 4 cells complete with valid rows: single12k_cold single12k_warm x4_cold x4_warm; MTP verified from the log: drafted=10924 accepted=7034; kernel GPU events: none
cells:
  single12k_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  single12k_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
  x4_cold ENGINE=vllm rc=0 seeds_done=[0 1 2] of [0 1 2]
  x4_warm ENGINE=vllm rc=0 seeds_done=[0 1 2 3] of [0 1 2 3]
