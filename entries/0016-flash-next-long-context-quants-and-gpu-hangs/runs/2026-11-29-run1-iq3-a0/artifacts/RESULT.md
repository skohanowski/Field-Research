# Run 1: UD-IQ3_XXS service-shape (A0, -c 196608 unified) 190k acceptance -- RESULT: FAIL (GPU hang; ABORTED, server crashed itself)

Date 2026-11-29 (UTC). Run dir: <harness>/runs/2026-11-29-run1-iq3-a0 (placed outside the field-research repo; the plan names no run dir for harness output).

## P0
- No `hf download`, no llama-server, 8401 free, VERIFY.md all 14 shards OK (start_fn dry-run + real run passed).
- Guard baseline written by operator: matrix-20261129/guard_baseline.txt (boot_id <boot-id> epoch=1795970652, derived_from the 1795970650.509508 "Cannot find any crtc" line). `guard_fn.sh --since-baseline` rc 0 (margin 72 C, mem 43 G).
- environment.md captured with tools/capture_environment.sh (environment.err = stderr).
## Commands
- env RUN_DIR MODEL_DIR=<models>/UD-IQ3_XXS MODEL_FILE=...-00001-of-00004.gguf ALIAS=local-flash-next-iq3-vulkan CTX=196608 KV_UNIFIED=1 SAMPLING=service BUDGET_S=5400; start_fn_vulkan.sh --dry-run rc 0; start_fn_vulkan.sh rc 0 (18:17:23Z, pid 116125). cmdline: cmdline.txt.
- wait_fn.sh RUN_DIR 196608 4 local-flash-next-iq3-vulkan 0.7 <model path> 1200 -> rc 0, healthy after 68.4 s.
- Warm-up: curl 16-token chat, HTTP 200, count_requests self-test count=1 expect=1 rc 0.
- long_ctx_probe.py single (probe_cmd.txt): 189,000 target, seed 1, timeout 7200, deadline 13:30Z Mon. Sent 18:18:5x; prompt 188,881 tokens (server log task.n_tokens).
## What happened
- Prefill ran at ~640 t/s at the start, 163 t/s average at 98k, 158 t/s average at 102,400/188,881 tokens (54%, 647 s) at 18:29:~.
- 18:29:54.364Z: kernel `amdgpu 0000:02:00.0 (card1, Vulkan1): ring comp_1.2.0 timeout, signaled seq=14689, emitted seq=14691`, then ring reset "succeeded", `device wedged, but recovered through reset`. Process llama-server pid 116125 named.
- server.log: `decode() failed: vk::Queue::submit: ErrorDeviceLost`, `terminate called after throwing vk::DeviceLostError` -> the server process exited. Probe: stream UNVERIFIED (no finish_reason, no usage), follow-up RemoteDisconnected, post-checks FAIL (kernel event, ErrorDeviceLost). Probe self-verdict FAIL (probe190k/result.json, exit by probe).
- Sampler guard trip at 18:30:00 (guard_rc=1), first seen by operator check at 18:30:04.
## Acceptance verdict: FAIL (hang in the first request, no usage.prompt_tokens/needles; also the plan's guard + DeviceLost items fail). Treat as serving FAIL / arm aborted, after-hang flag applies to any later run on this boot.
## Evidence (evidence/)
- journal_k_since_launch.txt, server_log_tail150.txt, sampler.log, kernel_events.txt, peers.log, devcoredump_card1.bin (copied with sudo -n cp from /sys/class/drm/card1/device/devcoredump/data at 18:30Z; card0 had none). Full server.log in run dir.
## Numbers
- load 68.4 s; after load VRAM sysfs 30437 / 30616 MiB (limit 30704), GTT 2390 / 933 MiB; last sample VRAM 30437/30696, GTT 2454/1014; MemAvailable ~40.4 GiB. vram_before.txt = 17,186,816 B per card. Server log shows `failed to fit params ... n_gpu_layers already set` warning (as in the incumbent). Buffers: Vulkan0 model 25734.63 + KV 1224+306 + RS 238.31 + compute 2833.60; Vulkan1 26043.97 + 1530 + 211.97 + 3360.36 (MiB); Vulkan_Host 497.32 + 3.79 + 1692.08. fit_verdict.py NOT run (per instruction).
- Requests: server `new prompt,` lines 2 (warm-up + 190k) in window; harness sent 3 (warm-up, probe, 16-token follow-up that never reached the server). Peer samples in window 22/22 OK (peer_check=OK all 26 samples). No foreign traffic seen; the count mismatch (2 vs 3) is explained by the failed follow-up.
- No tok/s final figures (no timings returned).
## Stop
- Server self-terminated ~18:29:55Z; no llama-server process, 8401 not listening, VRAM back to 17.2 MB baseline, GPUs busy 0%, 6-7 W. Sampler stopped via `touch stopping`. Nothing else started. Run 2 NOT started.

## Appendix A (appended after run 1; fit verdict and count note)
- fit_verdict.py (python3 -I fit_verdict.py --server-log server.log --sampler-log sampler.log --baseline vram_before.txt), rc=1, output (also in fit_verdict.out):
  `OVER VRAM (spills to GTT): card 1 buffers 31146.30 MiB > 30704 MiB | B={0: 30336.54, 1: 31146.3} G={0: 2441.1, 1: 1001.1} H=2193.19 failed_to_fit_warning=True`
- Request count: count_requests.sh server.log 287 412 2 returned `count=2 expect=2 rc=0` for the window holding the warm-up and the 190k request (the window's expectation excluded the follow-up). `--sum-sent sent_requests.log` returned 3 (warm-up, probe, 16-token follow-up). The difference of 1 is the follow-up sent to the already dead server (RemoteDisconnected), which produced no `new prompt,` line.

## Appendix B (follow-up instruction, 18:3xZ)
- No holders of /dev/dri/* or /dev/kfd (lsof, sudo -n lsof and sudo -n fuser all empty); no llama-server. lsmod: amdgpu use count 1.
- `sudo -n modprobe -r amdgpu` was DENIED by the permission classifier (Destructive or Unwanted Actions). Step ENDED per the refusal rule; no workaround tried. Steps C (baseline) and D (run 2) NOT done.
