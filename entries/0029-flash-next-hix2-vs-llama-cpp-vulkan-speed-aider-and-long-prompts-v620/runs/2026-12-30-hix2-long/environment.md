# Environment

`tools/capture_environment.sh` was not run for this folder. The harness captured the environment itself at the start of each arm (`artifacts/arm-L/env_capture.txt` at 2026-12-30T23:46:54Z, `arm-V` at 2026-12-31T00:18:44Z, `arm-K` at 00:51:24Z, `arm-X` at 01:31:31Z); those files are the run-time record, published scrubbed.

| item | value | captured |
|---|---|---|
| hardware profile | v620x2-vm, both cards used by every arm | at run time |
| GPU memory per card | 34342961152 bytes total (31.98 GiB, GPU ECC off); GTT limit 24952897536 bytes (23.24 GiB) per card | at run time, each arm |
| kernel | Linux 6.8.0-151-generic | at run time |
| kernel command line (amdgpu part) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` | at run time |
| amdgpu module | 7.1.9.31600000 | at run time |
| Vulkan packages | libvulkan1 1.3.275.0-1build1, mesa-vulkan-drivers 25.2.8-0ubuntu0.24.04.4 | at run time |
| GPU performance level | `auto` on both cards at the start of each arm | at run time |
| llama.cpp binary | sha256 `8f88bf1e...bff9e`, build 12191 (`6ef57cca0`), the same file as in the speed run of this entry | at run time (env capture, server log) |
| hix2 binary | sha256 `6a144517f5f1749632ba2f867aaa59f0202ae3097c6d263df65eb31f88572fed` (upstream fba1ca4 plus patch 0003, no trace), the same file as in the speed run of this entry; the running process's `/proc/PID/exe` hash equals it in every hix2 arm (`artifacts/arm-*/server.json`, `exe_sha256`) | at run time |
| locked-memory limit | 6,238,224,384 bytes (5.81 GiB) soft and hard (`artifacts/arm-V/proc_limits.txt`); hix2 pinned no memory in the arms (VmLck 0 in the cell snapshots) | at run time |
| host memory | MemAvailable at the lowest: 39.8 GiB (L), 40.4 (V), 34.9 (K), 22.8 (X), from the 1 Hz sampler (`artifacts/sampler.jsonl.gz`); the `kv-stream` log lines of K and X give a host mirror size | at run time |
| host | KVM guest, 46.5 GiB RAM, see [hardware/v620x2-vm.md](../../../../hardware/v620x2-vm.md) | after the fact, other runs |

The n-gram table of the FITQ file stays on disk in every hix2 arm (banner `ple_storage=disk`); its resident share per cell is in `artifacts/arm-*/ngram_cache.jsonl`. The page cache was not controlled between arms.
