# Run 2026-12-12-fn-q2-0-not-run

Planned and not run: the two Flash Next UD-Q2_0 arms of the rerun (`fn-q20-vulkan-t07` at 0.7/0.8/20 and `fn-q20-vulkan-t10` at 1.0/0.95/20). The harness checked the weights before each arm and recorded status `skipped_weights_incomplete`: the GGUF directory for UD-Q2_0 is not on disk (`artifacts/skipped-status-t07.txt`, `artifacts/skipped-status-t10.txt`, written 2026-12-12T23:51:12Z and 2026-12-13 about 04:44Z). No server was started and no aider stage ran for either arm; there are no figures. Why the UD-Q2_0 files are not on disk was not investigated.
