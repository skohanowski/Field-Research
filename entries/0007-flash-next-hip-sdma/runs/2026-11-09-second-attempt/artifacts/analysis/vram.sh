# Copy of the VRAM_CMD used by the monitoring loop.
#!/bin/bash
# usage: vram.sh  -- prints "gpu0_used_mb gpu1_used_mb gpu0_w gpu1_w" from amd-smi (GPU0=0000:01:00.0, GPU1=0000:02:00.0)
sudo -n amd-smi metric --power --mem-usage 2>&1 | awk '/^GPU:/{g=$2} /SOCKET_POWER:/{p[g]=$2} /^ *USED_VRAM:/{u[g]=$2} END{print u[0], u[1], p[0], p[1]}'
