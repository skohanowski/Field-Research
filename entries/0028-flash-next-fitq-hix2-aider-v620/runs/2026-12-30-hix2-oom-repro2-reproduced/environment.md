# Environment

Not captured at run time: no environment step was planned for this diagnostic run. Nothing below is a substitute for one.

| item | value |
|---|---|
| GPUs | the two Radeon Pro V620 cards of [v620x2-vm](../../../../hardware/v620x2-vm.md), both used, `ecc=off` in the hix2 banner |
| kernel, driver | not read in this run; the first window's environment capture (2026-12-29T22:18:40Z) and the second window's start record (2026-12-30T07:52:46Z) bracket it and both read Linux 6.8.0-151-generic with the same kernel command line. The boot was not checked for identity |
| engine | hix2 fba1ca4 plus the `HIX2_KV_TRACE` instrumentation, rebuilt with HIP (binary `f8c829b79ee4...`, prefix only), no patch |
| server command line | launch A: `artifacts/launchA/serveA.sh` (`--max-active-seqs 2 --max-seq-len 2048`); launch B: the first window's flags (`--max-active-seqs 4 --max-seq-len 49152`) |
| aider | the `aider-benchmark` image of the other runs, commit 5dc9490 (`artifacts/launchB/aider-diag-UNSCORED/aider_commit.txt`), container memory limit 12 GiB |
| production service | stopped for this work since 2026-12-29T22:18:18Z; no stop or restore was done in this run |
