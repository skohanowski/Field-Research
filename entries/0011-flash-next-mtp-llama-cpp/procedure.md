# Procedure

Commands as run on 2026-11-18, local paths replaced by variables and the numeric IPv4 loopback address written as `localhost`. The first test (the two no-head launches) used the harness in `artifacts/harness/`; the second test (the base and the head run) used the self-contained copy in `artifacts/sidecar-test/harness/` (not runnable as published). The harness launches the server, polls `/health` every 10 s for up to 1200 s with a watchdog, and would then have run the warm-up and the cells; for these runs it stopped at the failed start.

## vulkan-mtp

Environment: `LD_LIBRARY_PATH=$LLAMA_VK_SRC/build/bin GGML_VK_VISIBLE_DEVICES=0,1`.

```
$LLAMA_VK_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf --alias local-flash-next-iq3-vulkan -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Check: `grep -n -E "MTP|exiting" artifacts/server.log` in the run folder; the expected lines are those in the README.

## hip-mtp

Environment: `LD_LIBRARY_PATH=$LLAMA_HIP_SRC/build/bin HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0`.

```
$LLAMA_HIP_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf --alias local-flash-next-iq3 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type draft-mtp --spec-draft-n-max 3 --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Check: `grep -n -E "MTP|exiting" artifacts/server.log` in the run folder; the expected lines are those in the README.

## vulkan-base-sidecar (second test, 12:29 UTC)

Environment: `LD_LIBRARY_PATH=$LLAMA_VK_SRC/build/bin GGML_VK_VISIBLE_DEVICES=0,1` (the device indices were resolved at run time from `vulkaninfo` by PCI bus and the server's `--list-devices` had to show exactly two V620 devices and no software renderer; `artifacts/vk_devices.txt`). No speculative flag.

```
$LLAMA_VK_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf --alias local-flash-next-iq3-vulkan -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Cells run after a 16-token warm-up, each seed after a guard and a publisher snapshot (`artifacts/cells/*/bench_cmds.txt`, client `bench_conc.py`, not published): `single12k_cold` seeds 0 to 2 (12000-token prompt, 1 stream, 600 tokens), `single12k_warm` seeds 0 (primer) to 3, `x4_cold` seeds 0 to 2 (4 streams, 400 tokens), `x4_warm` seeds 0 (primer) to 3, `interference_2x40k` seeds 0 and 1 (two 40000-token prompts, the second sent at the first one's first token, 1500 tokens). Recompute: `python3 -I artifacts/analyze.py artifacts` in the run folder.

## vulkan-mtp-sidecar (second test, 12:46 UTC)

Same environment and cells as the base. Command line: the base plus `--spec-type draft-mtp --spec-draft-n-max 3 -md $HEAD_DIR/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf`:

```
$LLAMA_VK_SRC/build/bin/llama-server -m $MODEL_DIR/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf --alias local-flash-next-iq3-vulkan -dev Vulkan0,Vulkan1 -ngl 99 --split-mode layer --tensor-split 1,1 --lazy-mode on --load-mode none --spec-type draft-mtp --spec-draft-n-max 3 -md $HEAD_DIR/mtp-Qwen3.8-Flash-Next-Q4_K_M.gguf --host 0.0.0.0 --port 8400 -np 4 -c 196608 -b 4096 -ub 1024 -t 8 -tb 8 -ctk q8_0 -ctv q8_0 -fa on --no-cache-idle-slots -cram 0 --ctx-checkpoints 4 --no-context-shift --metrics --slots --jinja --reasoning off --reasoning-budget 0 --reasoning-format none --temp 0 -lv 4
```

Check: `grep -n -E "draft model|speculative|device lost|DeviceLost" artifacts/server.log` in the run folder. The head file comes from the `MTP/` folder of the publisher's repository (anonymous download, size and sha256 checked by the harness; `artifacts/sidecar-test/harness/download_sidecar.sh`).

## hip-base-sidecar and hip-mtp-sidecar (planned, not run)

Planned as the same pair on llama.cpp HIP (`HIP_VISIBLE_DEVICES=0,1 HSA_ENABLE_SDMA=0`, no `-dev`, both cards, layer split 1:1); not started because the sequencer aborted after the Vulkan head run (`artifacts/sidecar-test/report/fn-hip-base.status.txt`, `fn-hip-mtp.status.txt`).
