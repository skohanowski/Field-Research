#!/bin/bash
# cell_vllm.sh RUNDIR CELL [--dry-run] -- vLLM flavour of cells.sh (copy of vllm2/cell.sh behaviour: guard -> thermal -> watched bench -> row check),
# endpoint http://localhost:8300, --vllm --model local-qwen-3.8-27b --tokens-per-char 0.27, container liveness via docker ps. The watchdog (watch.sh) supervises it.
D=${1:?usage: cell_vllm.sh RUNDIR CELL [--dry-run]}; C=${2:?}; shift 2
exec "$(dirname "$(readlink -f "$0")")/cells.sh" "$D" vllm "$C" "$@"
