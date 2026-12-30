# Environment

Not captured at run time: no environment step was planned for this diagnostic run. Nothing below is a substitute for one.

| item | value |
|---|---|
| GPUs | the two Radeon Pro V620 cards of [v620x2-vm](../../../../hardware/v620x2-vm.md), both used; the hix2 banner in the launch log reads `ecc=off` |
| kernel, driver | not read in this run; the environment captures of the first window (2026-12-29T22:18:40Z) and the harness's start record of the second window (2026-12-30T07:52:46Z), which bracket this run, both read Linux 6.8.0-151-generic with the same command line and amdgpu 7.1.9.31600000 (the first window only). The boot was not checked for identity |
| engine | hix2 fba1ca4 plus the `HIX2_KV_TRACE` instrumentation, source build, ReleaseFast, gfx1030; launch 1 binary built without HIP (`c20c4c40...`), launch 2 binary rebuilt with HIP (`f8c829b79ee4...`) |
| checkpoint | Qwen3.8-Flash-Next FITQ 3.21 bpw, the file of the other runs |
| production service | stopped for this work since 2026-12-29T22:18:18Z (see the first window's run folder); no stop or restore was done in this run |
