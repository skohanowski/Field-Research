# Procedure

Placeholders: `<models>` model store, `<state>` container state directory, `<image>` = `docker.io/blivioniag/vllm-rdna:v0.31.0-extras`, `<out>` directory for probe output.

## Probe the device count (stock and preload)
The saved script [artifacts/d-probe.sh](artifacts/d-probe.sh) runs torch, amdsmi and HIP queries inside the image:

    OUT_DIR=<out> bash artifacts/d-probe.sh <case> <d1|d2> [extra docker args]

Pass `-e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0` as an extra argument for the preload case. The extra arguments of the original cases were not recorded.

## Tensor-parallel 2 launch (what served)
The two environment changes were applied to the Qwen3.8-27B GPTQ launcher, not to the Flash-Next AWQ launch; the Flash-Next launch with these changes was never run. The launcher that served is published as `start_vllm.sh` in [entry 0005](../0005-qwen-27b-vllm-tp2/) (`runs/2026-11-08-tp2-mtp/artifacts/`). Relative to the unmodified 27B launcher the changes are the two lines in [artifacts/launch-env-changes.diff](artifacts/launch-env-changes.diff):

    -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0
    -e VLLM_RDNA_AR=0

The served 27B launch also passed `--kv-cache-dtype auto`: `int8` is not a valid choice in 0.31 and `fp8` was rejected by the `RDNA_ATTN` backend. The model-specific flags of the 27B launch are in [entry 0005](../0005-qwen-27b-vllm-tp2/). [artifacts/phaseB-launch.txt](artifacts/phaseB-launch.txt) is the Flash-Next launch that failed, as run.
