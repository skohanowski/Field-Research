# Run I3: UD-IQ3_XXS -c 196608 (service flags), 190k probe only (repeat of run 1), NO perf logger, lockup_timeout=2000,10000,2000,2000 (compute 10 s) -- AFTER THREE GPU HANGS ON THIS BOOT
Main-session instruction recorded (INSTRUCTION_NOTE.txt): config known OVER VRAM; for THIS run only the probe was sent although fit_verdict says OVER, to see whether the over-full case completes under the 10 s timeout.
Launch 22:30:35Z pid 170423 (start_fn rc 0), healthy after 72.9 s. Warm-up 1/1.
Post-load fit: OVER rc 1 | card 1 buffers 31146.30 MiB > 30704 | B={0: 30336.54, 1: 31146.3} G={0: 501.1, 1: 0.1} H=2193.19 failed_to_fit_warning=True (identical B to run 1). Probe sent per the instruction.
Probe 190k: PASS. prompt_tokens 188,881, 3/3 needles, finish stop, TTFT 1596.8 s, prefill 118.3 t/s average, decode 24.7 t/s, wall 1598.9 s. Post-checks PASS.
Batch curve (batch_analysis.txt, s per 4096 batch median/max): 0-25k 11.3/13.6; 25-50k 23.8/26.4; 50-75k 28.7/32.5; 75-100k 43.3/48.0; 100-125k 51.8/56.8; 125-150k 37.3/38.1; 150-175k 41.3/51.3; 175-200k 49.5/51.3. Max 56.8 s ending at 114,688. Run 1 curve is identical to 100k (45-48 s, 44.9 s at 102,400, where it hung). The slow region was passed and survived to 188,881 tokens.
Memory: card0 VRAM ~30,434-30,619, card1 30,692-30,696 MiB (full); GTT peak card0 2,616, card1 1,413 MiB (sampler.log). fit_verdict_end OVER rc 1, G={0: 2603.1, 1: 1400.1}.
amd-smi: max hotspot 58/59 C, mem temp 38/40 C, max power 250/251 W.
End: guard --since launch rc 0, kernel_events empty, 0 DeviceLost, count_requests 3/3, --sum-sent 3, peers 58/58 OK, min MemAvailable ~33 GiB.
Stop: SIGTERM own pid 170423 at ~22:59:40Z; 8401 closed, baseline VRAM, guard rc 0.
