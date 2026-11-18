#!/bin/bash
# run_vllm.sh RUNDIR [--dry-run]   (MTP=2 KVD=auto by default; MTP=0 disables speculative decoding)
# Copy of vllm2/run-tp2-v031-fixed.sh with these changes only: (1) defaults MTP=2 KVD=auto (the settings that worked, FR entry 0005 procedure.md:22; the original default KVD=int8 is invalid);
# (2) NO `docker pull` (not read-only: a missing image fails closed instead); (3) NO `mkdir -p` of the state dirs (outside the folder this night may write: they must already exist);
# (4) no `exec`, so the start can be verified and recorded; (5) one-server check, 900 s marker ($MARKER, old markers read-only), guard, `sudo -n` on the docker calls the wrapper makes;
# (6) the diff-against-original line is dropped (the original path is relative to the old folder). Container name, port, image, every -e variable and every serve flag are verbatim.
# sudo used: `sudo -n docker image inspect` / `inspect` (read), `sudo -n docker rm -f vllm-v031` and `sudo -n docker run -d ...` exactly as the wrapper does.
source "$(dirname "$(readlink -f "$0")")/common.sh"
DRY=0; POS=(); for a in "$@"; do if [ "$a" = --dry-run ]; then DRY=1; else POS+=("$a"); fi; done
D=${POS[0]:?usage: run_vllm.sh RUNDIR [--dry-run]}
IMG=docker.io/blivioniag/vllm-rdna:v0.31.0-extras
ST=$VLLM_STATE
MTP=${MTP:-2}; KVD=${KVD:-auto}
[[ "$MTP" =~ ^[0-9]+$ ]] || { echo "ABORT: MTP='$MTP' not an integer"; exit 2; }
if [ "$MTP" != "0" ]; then SPEC=(--speculative-config "{\"method\":\"mtp\",\"num_speculative_tokens\":$MTP}"); else SPEC=(); fi
GRP_RENDER=$(getent group render | cut -d: -f3); GRP_VIDEO=$(getent group video | cut -d: -f3)
CMD=(sudo -n docker run -d --name $VLLM_CONT --network=host --ipc=host --shm-size 16g
  --device /dev/kfd --device /dev/dri --group-add "$GRP_RENDER" --group-add "$GRP_VIDEO"
  --security-opt seccomp=unconfined --ulimit memlock=-1 --restart=no
  -v $VLLM_MODEL_DIR:/model:ro -v $ST/hf:$CONTAINER_HOME/.cache/huggingface -v $ST/compile-cache:/compile-cache -v $ST/triton-cache:/triton-cache
  -e LD_PRELOAD=/opt/rocm/core-7.14/lib/libamd_smi.so.26.5.0 -e HIP_VISIBLE_DEVICES=0,1 -e ROCR_VISIBLE_DEVICES=0,1 -e HSA_OVERRIDE_GFX_VERSION=10.3.0
  -e VLLM_WORKER_MULTIPROC_METHOD=spawn -e GPU_MAX_HW_QUEUES=2 -e VLLM_ROCM_USE_AITER=0 -e VLLM_ROCM_USE_AITER_MOE=0
  -e VLLM_RDNA_FORCE_FP16=1 -e TORCH_BLAS_PREFER_HIPBLASLT=0 -e VLLM_BATCH_INVARIANT=0
  -e VLLM_USE_RDNA2_FA=1 -e VLLM_FA_RDNA2_GQA_DECODE=1 -e VLLM_USE_V2_MODEL_RUNNER=1
  -e VLLM_RDNA_AR=0 -e VLLM_RDNA_AR_MAX_KB=64 -e VLLM_RDNA_AR_ONESHOT_KB=64
  -e PYTORCH_TUNABLEOP_ENABLED=0 -e PYTORCH_TUNABLEOP_TUNING=0 -e PYTORCH_TUNABLEOP_HIPBLASLT_ENABLED=0
  -e HSA_FORCE_FINE_GRAIN_PCIE=1 -e HSA_ENABLE_SDMA=0 -e OMP_NUM_THREADS=8
  -e VLLM_CACHE_ROOT=/compile-cache -e TRITON_CACHE_DIR=/triton-cache -e VLLM_LOG_STATS_INTERVAL=10
  "$IMG" serve /model --served-model-name $VLLM_ALIAS --host localhost --port $VLLM_PORT
  --attention-backend RDNA_ATTN --tensor-parallel-size 2 --dtype float16 --quantization gptq
  --max-model-len 131072 --gpu-memory-utilization 0.92 --kv-cache-dtype $KVD
  --max-num-seqs 4 --max-num-batched-tokens 8192 --enable-chunked-prefill --enable-prefix-caching
  --enable-prompt-tokens-details --language-model-only --skip-mm-profiling
  --compilation-config '{"mode":3,"cudagraph_mode":"FULL_DECODE_ONLY"}' "${SPEC[@]}")
need_ok(){ local missing=0 p; for p in "$VLLM_MODEL_DIR" "$ST/hf" "$ST/compile-cache" "$ST/triton-cache"; do [ -e "$p" ] || { echo "MISSING $p"; missing=1; }; done; return $missing; }
image_digest(){ docker inspect --format '{{index .RepoDigests 0}}' "$IMG" 2>/dev/null || sudo -n docker inspect --format '{{index .RepoDigests 0}}' "$IMG" 2>/dev/null; }
if [ $DRY = 1 ]; then
  echo "[dry-run] run_vllm: MTP=$MTP KVD=$KVD container=$VLLM_CONT port=$VLLM_PORT alias=$VLLM_ALIAS RUNDIR=$D (nothing executed, no files created)"
  echo "[dry-run] paths: $(need_ok && echo 'model dir and state dirs exist (libamd_smi.so.26.5.0 is loaded inside the container, cannot be checked without starting it)')"
  echo "[dry-run] image present: $(docker image inspect "$IMG" --format '{{.Id}} {{.Size}} B' 2>&1 | head -1) ; digest: $(image_digest)"
  echo "[dry-run] model dir listing: $(ls "$VLLM_MODEL_DIR" | tr '\n' ' ')"
  echo "[dry-run] check: assert_one_server -> abort(9); now: $(assert_one_server 2>&1 && echo none-up)"
  echo "[dry-run] check: >=$SPACING_S s since max(${OLD_MARKERS[*]} $MARKER) -> abort(15); now remaining: $(spacing_remaining 2>&1) s"
  echo "[dry-run] run: GUARD_SINCE_UPTIME=<run start uptime> $GUARD ; abort(10) -> $D/guard_before.txt ; record vram_before.txt meminfo_at_launch.txt sda_base.txt svm_base.txt launch_epoch.txt image_digest.txt; writes $MARKER"
  echo "[dry-run] then: sudo -n docker rm -f $VLLM_CONT (wrapper line 21; harmless if absent)"
  printf '[dry-run] launch:'; printf ' %q' "${CMD[@]}"; echo
  echo "[dry-run] then: $ON/sampler.sh $D/sampler.log $D vllm $VLLM_CONT ; poll_vllm.sh waits for /v1/models"
  exit 0
fi
need_ok >/dev/null || { need_ok; echo "ABORT: required path missing (no mkdir/pull is done by this script)"; exit 2; }
assert_one_server || { echo "ABORT: a server is up or cannot be excluded"; exit 9; }
[ -e "$D/container.id" ] && { echo "ABORT: $D/container.id exists; use a fresh run folder"; exit 12; }
mkdir -p "$D"
rem=$(spacing_remaining) || { echo "ABORT: marker problem"; exit 15; }
[ "$rem" = 0 ] || { echo "ABORT: $rem s still needed since the previous server start (need $SPACING_S)"; exit 15; }
dig=$(image_digest); [ -n "$dig" ] || { echo "ABORT: image $IMG not present (no pull is done)"; exit 2; }
echo "RESOLVED_IMAGE_DIGEST $IMG $dig $(ts)" | tee -a "$D/image_digest.txt"
g=$("$GUARD"); rc=$?; echo "$g" > "$D/guard_before.txt"; echo "$g"
[ $rc = 0 ] && [[ "$g" == guard* ]] || { echo "GUARD FAIL rc=$rc"; exit 10; }
{ echo "vram_mb_sysfs=$(gpu_vram_mb)"; echo "power_w_publisher=$(gpu_power_w)"; echo "vram.sh(amd-smi): $(timeout 60 "$VRAM_SH" 2>&1 | tail -1)"; } > "$D/vram_before.txt"; cat "$D/vram_before.txt"
cut -d' ' -f1 /proc/uptime > "$D/svm_base.txt"
awk '$3=="sda"{print $6}' /proc/diskstats > "$D/sda_base.txt"
grep -E '^(MemAvailable|Cached|MemFree)' /proc/meminfo > "$D/meminfo_at_launch.txt"
printf '%q ' "${CMD[@]}" > "$D/docker_cmd.txt"; echo >> "$D/docker_cmd.txt"
echo "$VLLM_ALIAS" > "$D/alias.txt"
sudo -n docker rm -f $VLLM_CONT >/dev/null 2>&1 || true
date +%s > "$MARKER"
date +%s.%N > "$D/launch_epoch.txt"
echo "$(ts) launching $(basename "$D")" | tee "$D/start.time"
cid=$("${CMD[@]}" 2> "$D/docker_run.err"); rc=$?
echo "$cid" > "$D/container.id"
[ $rc = 0 ] && [ -n "$cid" ] || { echo "ABORT: docker run failed rc=$rc: $(head -c 300 "$D/docker_run.err")"; exit 13; }
sleep 3
dk_ps | awk '{print $1}' | grep -qx "$VLLM_CONT" || { echo "ABORT: container $VLLM_CONT not running 3 s after start"; exit 13; }
setsid nohup "$ON/sampler.sh" "$D/sampler.log" "$D" vllm "$VLLM_CONT" > /dev/null 2>&1 < /dev/null &
echo "container $cid"
