# Step 3 rerun, strictly one card at a time (ECC on), 2026-11-30
Helper: seq_run.sh (noclobber, one card per call). Dry 10:45:01-10:45:31 (01:00.0), 10:45:36-10:46:07 (02:00.0). Full D=900: 01:00.0 10:46:11-11:01:12Z, 02:00.0 11:01:17-11:16:18Z. Clock check CLOCK_OK before every start; never two memtest processes (pgrep checked in script). Deviation: per-run cwd dirs run_<phase>_<pci> in this directory instead of $M/run_<pci>; full runs ran as background jobs (900 s exceeds the 600 s foreground limit).

## 0000:01:00.0: PASS
- (a) log has one device line: `1: Bus=0x01:00 DevId=0x73A1   30GB AMD Radeon Pro V620 (RADV NAVI21)`; `Standard 5-minute test of 1: Bus=0x01:00 ...`
- (b) fdinfo (full_0000:01:00.0_fdinfo.txt): 30 samples, one worker each; `drm-pdev: 0000:01:00.0` `drm-memory-vram: 24051992 KiB`; other-card fds 12 KiB.
- (c) full_0000:01:00.0_sysfs.txt: baseline both cards vram_used=17186816 busy=0; during run card 01 vram_used=24646438912 busy up to 99; card 02 vram_used=17211392 busy=0 in all 30 samples.
- Strings: `Standard 5-minute test PASSed!`, 31 iteration lines (last `8318 iteration. Passed 30.0824 seconds written: 5343.8GB ... checked: 6412.5GB`), final `memtest_vulkan: no any errors, testing PASSed.`, no error lines. Coverage 5343.8 GB written, 6412.5 GB checked (24628531200 B per pass).
## 0000:02:00.0: PASS
- (a) `1: Bus=0x02:00 DevId=0x73A1 ...`; `Standard 5-minute test of 1: Bus=0x02:00 ...`
- (b) 30 samples; `drm-pdev: 0000:02:00.0` `drm-memory-vram: 24051992 KiB`; other-card fds 12 KiB.
- (c) baseline both 17186816 busy=0; card 02 vram_used=24646438912 busy up to 99; card 01 17211392 busy=0 in all 30 samples.
- Strings: Standard PASSed, 31 iteration lines (last `8320 iteration. Passed 30.0800 seconds written: 5343.8GB ... checked: 6412.5GB`), final PASSed line, no errors. Coverage same.
## Counters and kernel
umc_err_count ue/ce/de = 0/0/0 both cards before and after; gpu_vram_bad_pages empty both before and after (counters_before.txt, counters_after.txt, diff identical). journalctl -k since 10:44:58Z: no amdgpu lines.
End state: no memtest process; both cards vram_used=17186816.
