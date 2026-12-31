# Environment

`tools/capture_environment.sh` was not run for this folder. The harness captured the environment itself at the start of each arm (`artifacts/arm-L/env_capture.txt` at 2026-12-30T17:52:26Z, `arm-H` at 18:08:52Z, `arm-T` at 2026-12-30T18:28:12Z); those files are the run-time record and are published scrubbed (the host name, the root device id and the thermal publisher's host field replaced).

| item | value | captured |
|---|---|---|
| hardware profile | v620x2-vm, both cards used by every arm | at run time |
| GPU memory per card | 34342961152 bytes total in the capture, 31.98 GiB (GPU ECC off) | at run time, each arm |
| kernel | Linux 6.8.0-151-generic, `PREEMPT_DYNAMIC` | at run time |
| kernel command line (amdgpu part) | `amdgpu.ras_enable=0 amdgpu.lockup_timeout=2000,10000,2000,2000` (plus `crashkernel=512M`) | at run time |
| amdgpu module | 7.1.9.31600000 | at run time |
| Vulkan packages | libvulkan1 1.3.275.0-1build1, mesa-vulkan-drivers 25.2.8-0ubuntu0.24.04.4 | at run time |
| ROCm userspace | not used by hix2 (server log backend `kfd_aql`); the capture prints `rocm: NA` | at run time |
| GPU performance level | `auto` on both cards, before each arm; 164 clock samples of arm T all `auto` (`artifacts/arm-T/resources.json`) | at run time |
| llama.cpp binary | sha256 `8f88bf1e...bff9e`, build 12191 (`6ef57cca0`) | at run time (env capture, server log line) |
| hix2 binary | sha256 `6a144517f5f1749632ba2f867aaa59f0202ae3097c6d263df65eb31f88572fed`, upstream fba1ca4ac8950d1295f6fcbcbd8c36448a9827ac plus patch 0003 only, no trace; hsaco manifest sha256 `c2409bcf...57b260`; built 2026-12-30T16:29Z to 16:55Z with zig 0.17.1 ReleaseFast, `-Dgpu-arch=gfx1030 -Dbuild-hip=true` (`artifacts/BUILD-NOTES.txt`) | at run time (pin file `artifacts/HIX2_BINARY_SHA256`) |
| MemAvailable at arm start | 41.42 GiB (L), 41.78 GiB (H), 42.64 GiB (T) (kB divided by 1048576, `artifacts/arm-*/env_capture.txt`) | at run time |
| host | KVM guest, 46.5 GiB RAM, see [hardware/v620x2-vm.md](../../../../hardware/v620x2-vm.md) | after the fact, other runs |

hix2's n-gram table (about 48.3 GiB of the 98.5 GiB FITQ file) was not pinned in memory; its resident share is recorded around every cell in `artifacts/arm-*/ngram_cache.jsonl` (arms H and T: 0.01 GiB resident after warm-up, 0.96 GiB after the first cold cell, 2.38 GiB after the last cell, in each file). The page cache was not controlled between arms.
