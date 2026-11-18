#!/usr/bin/env bash
# Build repro.hip for gfx1030 (compile only; does not touch the GPUs).
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HIPCC="$(command -v hipcc || true)"
[ -n "$HIPCC" ] || HIPCC=/opt/rocm/bin/hipcc
[ -x "$HIPCC" ] || { echo "hipcc not found" >&2; exit 1; }
set -x
"$HIPCC" -O2 -std=c++17 --offload-arch=gfx1030 -pthread -o "$here/repro" "$here/repro.hip"
