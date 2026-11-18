#!/usr/bin/env bash
# Usage: d-probe.sh <case> <mode: d1|d2> [docker-extra-args...] ; env flags via EXTRA_ENV (array string)
set -uo pipefail
RD=${OUT_DIR:?directory for probe outputs}
c=$1; mode=$2; shift 2
IMG=docker.io/blivioniag/vllm-rdna:v0.31.0-extras
if [ "$mode" = d1 ]; then
 INNER='echo "== rocminfo"; rocminfo > /out/rocminfo-'$c'.txt 2>&1; echo rc=$?; grep -E "Name:.*gfx|Marketing" /out/rocminfo-'$c'.txt | head -20; echo "== smi"; which rocm-smi amd-smi; echo "== amdgpu ver"; cat /sys/module/amdgpu/version; echo "== dev"; ls -l /dev/kfd /dev/dri; echo "== id"; id; echo "== env"; env | grep -iE "HSA|HIP|ROCR|HCC|GPU"; '
else INNER=''; fi
INNER+='echo "== torch"; python3 - <<PYEOF
import torch, os
print(torch.__version__, torch.version.hip, torch.cuda.is_available(), "device_count", torch.cuda.device_count(), "visible", os.environ.get("HIP_VISIBLE_DEVICES"), os.environ.get("ROCR_VISIBLE_DEVICES"))
try:
    import amdsmi; amdsmi.amdsmi_init(); print("amdsmi handles", len(amdsmi.amdsmi_get_processor_handles()))
except Exception as e: print("amdsmi EXC", repr(e))
try:
    print("C getDeviceCount", torch._C._cuda_getDeviceCount())
except Exception as e: print("C getDeviceCount EXC", repr(e))
try:
    torch.cuda.init(); print("init ok")
    print("cur", torch.cuda.current_device())
except Exception as e: print("init EXC", repr(e))
try:
    x=torch.ones(2,device="cuda:0"); print("tensor ok", x.sum().item())
except Exception as e: print("tensor EXC", repr(e))
PYEOF
echo "== hip"; python3 -c "import ctypes; h=ctypes.CDLL(\"libamdhip64.so\"); n=ctypes.c_int(); print(h.hipGetDeviceCount(ctypes.byref(n)), n.value)"'
sudo -n docker run --rm --entrypoint bash --network=host --ipc=host --shm-size 16g \
  --device /dev/kfd --device /dev/dri "$@" -v $RD:/out \
  "$IMG" -lc "$INNER" > $RD/d-$c.out 2> $RD/d-$c.err
echo "exit=$?" >> $RD/d-$c.out
