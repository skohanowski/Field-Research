# Run I2: UD-Q2_K_XL -c 229376 (service flags), 190k probe only (repeat of run 5), NO perf logger, lockup_timeout=2000,10000,2000,2000 (compute 10 s) -- AFTER THREE GPU HANGS ON THIS BOOT
Flags: AFTER_GPU_HANG_FLAG.txt, invariants.txt. Launch 22:01:22Z pid 164721 (start_fn rc 0), healthy after 62.8 s. Warm-up 1/1.
Post-load fit: fits rc 0 | B={0: 29996.16, 1: 29590.21} G={0: 2281.1, 1: 0.1} H=2281.44 failed_to_fit_warning=True (same as run 5; proceeded).
Probe 190k: PASS. prompt_tokens 188,881, 3/3 needles, finish stop, TTFT 980.4 s, prefill 192.7 t/s average (run 5 was ~325 t/s to 114k before its hang), decode 24.4 t/s, wall 982.5 s. Post-checks PASS.
Batch curve (batch_analysis.txt, s per 4096-token batch, median/max): 0-25k 4.8/5.1; 25-50k 16.2/17.0; 50-75k 16.1/18.3; 75-100k 21.6/22.6; 100-125k 24.7/26.7; 125-150k 20.6/21.6; 150-175k 35.6/50.1; 175-200k 37.3/50.3. Max 50.3 s ending at 180,224 (50.1 s at 172,032). Run 5 curve identical up to its end (24.4 s median at 100-125k, max 25.5 s at 106k; hung at ~114k). The slow region was reached and survived.
Memory: card0 VRAM 30,110 flat, card1 VRAM rose 29,743 -> 30,581 MiB (of 30,704) and card1 GTT was 329-368 MiB at 22:14-22:17Z (late prefill), back to 16 at 22:19Z; card0 GTT 2,334 -> 2,704.
amd-smi (5 s): max hotspot 65/64 C, max memory temp 44/40 C, max power 251/251 W, max gfx util 99%.
End: fit_verdict_end rc 0 fits G={0: 2691.1, 1: 371.1}. guard --since launch rc 0, kernel_events empty, 0 DeviceLost. count_requests 3/3, --sum-sent 3, peers 37/37 OK. Min MemAvailable ~36 GiB.
Stop: SIGTERM own pid 164721 at ~22:20:30Z; 8401 closed, VRAM baseline. amd-smi pids in amdsmi.pid (killed).
