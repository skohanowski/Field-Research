---
title: vLLM 0.31.0+rdna container sees zero GPUs, and the fix
date: 2026-11-07
outcome: worked
hardware: v620x2-vm
tags: [vllm, rocm, rdna2, gfx1030, amdsmi, device-count, tensor-parallel, v620, container]
summary: In the vLLM 0.31.0+rdna container torch reports 0 GPUs although HIP lists both; preloading the image's ROCm 7.14 libamd_smi gives 2, and with VLLM_RDNA_AR=0 tensor-parallel 2 initialises; the Flash-Next AWQ boot that first failed was never retried.
formerly: [E0001]
---

## Takeaway
In the `vllm-rdna:v0.31.0-extras` container on two Radeon Pro V620 cards, `torch.cuda.device_count()` returns 0 although HIP and `rocminfo` list both GPUs. Starting the container with `LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0` gave a count of 2, and adding `VLLM_RDNA_AR=0` (HIP reports no peer access between the two cards) let tensor-parallel 2 initialise; the Qwen3.8-27B GPTQ launch with those two changes is the one that served ([0005](../0005-qwen-27b-vllm-tp2/)). The Flash-Next AWQ model whose boot first exposed the problem was never retried with the fixes, so whether it runs on vLLM here is unknown.
Confidence: one operator, one machine, one image; every probe is a single run, and the mechanism behind the zero count and the later error is not established.

## Setup
| label | engine, build | model | differs | GPUs used | kernel / driver / runtime | env captured |
|---|---|---|---|---|---|---|
| stock | vLLM 0.31.0+rdna, torch 2.12.0+rocm7.14.0, HIP 7.14.60850; image digest sha256:16cbf6a09c879b2c69012c60bed4eb935e3029839bc641d1a9574931e8b9f127; vLLM build commit unknown | Flash-Next AWQ W4A16 (boot 1) | no preload, `VLLM_RDNA_AR=1` | 2 | amdgpu 7.1.9.31600000 at run time; kernel not recorded at run time (6.8.0-149-generic after the fact, see hardware profile) | partial: no capture script was run; the probe files record the driver and library versions |
| preload | same image | Qwen3.8-27B GPTQ (attempts 1 and 2) | `LD_PRELOAD` of the `core-7.14` libamd_smi, `VLLM_RDNA_AR=1` | 2 | same | same |
| preload + AR off (the fix) | same image | Qwen3.8-27B GPTQ (attempt 3 and the serving launch) | `LD_PRELOAD` as above and `VLLM_RDNA_AR=0` | 2 | same | same |

Hardware profile: [v620x2-vm](../../hardware/v620x2-vm.md). Flash-Next launch: tensor-parallel 2, expert parallel, MTP with 2 drafts, `--kv-cache-dtype fp8`, `HIP_VISIBLE_DEVICES=0,1`, `ROCR_VISIBLE_DEVICES=0,1`, `HSA_OVERRIDE_GFX_VERSION=10.3.0` (full command in [artifacts/phaseB-launch.txt](artifacts/phaseB-launch.txt)).

## Results
This entry has no measured runs; the table lists the probes and launch attempts. Times are UTC.

| config | scenario | figures | status | source |
|---|---|---|---|---|
| stock | Flash-Next AWQ boot, TP 2, 2026-11-07 21:39:03 | both workers: `rdna_ar: peer access to device 1: invalid device ordinal`, then `CUDA error: invalid device ordinal`; no weights loaded | failed: stopped after this one boot | artifacts/phaseB-boot-failure.txt, artifacts/phaseB-launch.txt |
| stock | `device_count` probes A to D, W to Z, `diag` (2026-11-07) | count 0 in every case, with the visibility variables set or unset | failed: zero count (what A to D varied is unknown) | artifacts/probes-2026-11-07.txt |
| stock | cases D1, D2a to D2e, D2h, D2n, D2r (2026-11-08) | torch count 0; amdsmi handles 0 where printed; HIP device count 2; `C getDeviceCount` 2; tensor created on `cuda:0` | failed: zero count; HIP itself fine | artifacts/probes-2026-11-08.txt |
| preload | cases F1 and F3 (with `core-7.14` libamd_smi, per the run notes) | torch count 2, amdsmi handles 2 | worked | artifacts/probes-2026-11-08.txt |
| preload of the other copy | case F2 (copy bundled in `_rocm_sdk_core`, per the run notes) | torch count 0, amdsmi handles 0 | failed: zero count | artifacts/probes-2026-11-08.txt |
| stock | amdsmi load order | handles 2 when amdsmi is initialised before `import torch`, 0 after the import | observation | artifacts/probes-2026-11-08.txt |
| preload | peer-access probe | `can_device_access_peer` False both ways; `hipDeviceEnablePeerAccess` returns 101 (`invalid device ordinal`) both ways | observation: no peer access | artifacts/probes-2026-11-08.txt |
| preload | 27B GPTQ attempt 1, 03:40:39 | stopped at argument parsing: `--kv-cache-dtype int8` is not a valid choice in 0.31 | failed | artifacts/step6-launch-failures.txt |
| preload | 27B GPTQ attempt 2, 03:41:46 | same peer-access warning and `invalid device ordinal`, raised from the speculator's input-buffer allocation (`input_batch.py:25`); `PYNCCL` backend was selected | failed | artifacts/step6-launch-failures.txt |
| preload + AR off | 27B GPTQ attempt 3, 03:56:55 | no `invalid device ordinal`; the `RDNA_ATTN` backend rejected the fp8 KV cache (`kv_cache_dtype not supported`) | failed: separate fault | artifacts/step6-launch-failures.txt |
| preload + AR off | 27B GPTQ with `--kv-cache-dtype auto` (fp16) | tensor-parallel 2 served | worked | [entry 0005](../0005-qwen-27b-vllm-tp2/) (launch change: artifacts/launch-env-changes.diff) |
| any | Flash-Next AWQ with both fixes | not retried | not-run: never planned after the fix; whether it runs is unknown | none |

## What went wrong
- **Symptom.** `torch.cuda.is_available()` is `True` but `device_count()` is 0, and the Flash-Next tensor-parallel 2 boot failed with `invalid device ordinal`. Whether the zero count caused that error was not tested. The first sighting was the Flash-Next boot above.
- **Not a factor, from the probes.** Setting `HIP_VISIBLE_DEVICES` and `ROCR_VISIBLE_DEVICES` to `0,1`, to only one of them or to neither all gave 0. HIP itself was fine in every 2026-11-08 case (device count 2). Container flags tried in D2a to D2e did not change the count, but which case used which flag was not recorded.
- **What changed it.** Before CUDA initialisation, torch on ROCm takes its count from amdsmi and uses it whenever it is 0 or above ([artifacts/torch-device_count-source.txt](artifacts/torch-device_count-source.txt)). The amdsmi handle count was 2 when initialised before `import torch` and 0 after it, and after the import a second `libamd_smi` (bundled in `_rocm_sdk_core`) is mapped. Preloading the `core-7.14` copy gave 2; preloading the bundled copy left 0 (F2; which copy each case preloaded is per the run notes, not in this entry's files). The three copies in the image have different md5 sums.
- **Peer access.** HIP reports no peer access between the two cards, and the vLLM RDNA all-reduce fails to initialise with `invalid device ordinal`. With `VLLM_RDNA_AR=0` the `rdna_ar` peer-access error no longer appeared in attempt 3. The other place the error was seen, `pynccl.py:189` in the Flash-Next boot ([artifacts/phaseB-boot-failure.txt](artifacts/phaseB-boot-failure.txt)), did not appear in attempt 2 either, which had the preload and `VLLM_RDNA_AR=1`; attempt 2 failed at `input_batch.py:25` instead. No run with the count at 0 and `VLLM_RDNA_AR=0` exists, so the two faults' separate contributions to the first failure are not separated.
- **Next fault.** After both fixes, the fp8 KV cache was rejected by the attention backend; `--kv-cache-dtype auto` (fp16) was used instead (see entry 0005).
- **Unresolved.** How the failed peer-access call leads to the later error; why the bundled `libamd_smi` returns zero handles on this host; whether hardware peer access is truly unavailable (only HIP and torch queries were run; PCI topology and driver settings were not examined).

## How we know
The probes are single runs. The probe scripts of 2026-11-07 and the docker arguments of each 2026-11-08 case were not saved; only the 2026-11-08 cases from D2b onward came from the saved [artifacts/d-probe.sh](artifacts/d-probe.sh). No environment was captured on 2026-11-07. An `amd-smi` capture of 2026-11-08 03:39 (host-side; capture command not recorded) reports tool and library 27.1.0, amdgpu 7.1.9.31600000 and ROCm version 10.1.0, whereas the container carries ROCm 7.14. A static estimate made at the time, not measured, was that the Flash-Next checkpoint's per-layer embedding table, held in BF16 and far larger than host memory, could not be pinned there; the boot ended before loading weights.

## Sources
- [artifacts/phaseB-launch.txt](artifacts/phaseB-launch.txt), [artifacts/phaseB-boot-failure.txt](artifacts/phaseB-boot-failure.txt): the Flash-Next boot (host paths replaced by placeholders).
- [artifacts/probes-2026-11-07.txt](artifacts/probes-2026-11-07.txt), [artifacts/probes-2026-11-08.txt](artifacts/probes-2026-11-08.txt), [artifacts/d-probe.sh](artifacts/d-probe.sh): probes and the probe script.
- [artifacts/step6-launch-failures.txt](artifacts/step6-launch-failures.txt), [artifacts/launch-env-changes.diff](artifacts/launch-env-changes.diff): the 27B launches and the two environment changes.
- [artifacts/torch-device_count-source.txt](artifacts/torch-device_count-source.txt), [artifacts/amd-smi-version.txt](artifacts/amd-smi-version.txt).
- Serving after the fix: [entry 0005](../0005-qwen-27b-vllm-tp2/). Commands: [procedure.md](procedure.md).
