# Environment

Not captured at run time, and no capture was taken afterwards. Everything below is what the run's own per-ask records show, plus labelled assumptions.

- Model: `qwen4-35b-hi2` as the server names it in every response (the request and the response carry the same name). Which checkpoint revision of that name was loaded is unknown. Setting of this run: a hard thinking cap of 4,096 tokens, `max_tokens` 6144.
- Server engine: the per-ask response records the fingerprint `vllm-0.34.0.post2.dev114+gc534871d9-tp2-ep-1b2df333` in 252 of 252 asks, read as a vLLM fork build `0.34.0.post2.dev114+gc534871d9` run with tensor parallel 2 and expert parallel (the same build string as entry 0023). Engine build commit: `c534871d9`. The soft close arms also depend on an experimental server side plug-in whose version is unknown.
- Hardware: assumed to be the [v620x2-vm](../../../../hardware/v620x2-vm.md) profile (two GPUs, from `tp2` in the fingerprint, and the same engine build as entry 0023). The run records do not name the machine, so this is an inference, not a capture. GPUs used: 2 (inferred). Kernel, GPU driver, runtime, hypervisor and GPU state (ECC, clock level) during this run: unknown; the profile's values were read on other dates and are not shown to hold for 2026-12-20.
- Client: a harness script posting the request and reading the response, calling the server over HTTPS; the client host and its details were not captured. Requests were sent one at a time.
- Model identity: client side only. The response's model field and the fingerprint are the server's own statements; there is no independent witness that the named checkpoint was loaded.
