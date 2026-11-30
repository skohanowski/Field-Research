#!/usr/bin/env bash
# Usage: run_aider_hosted.sh MODEL_ID RESULTS_DIR EXERCISES_DIR THREADS   (key via --env-file only; never printed)
set -u
MODEL_ID="${1:?model id}"; RESULTS_DIR="${2:?results dir}"; SUBSET_DIR="${3:?exercises dir}"; THREADS="${4:?threads}"
n=$(find "$SUBSET_DIR" -mindepth 4 -maxdepth 4 -type d -path '*/exercises/practice/*' | wc -l)
[ "$n" = 60 ] || { echo "ERROR: subset has $n exercises, expected 60" >&2; exit 2; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SETTINGS_FILE="${SETTINGS_FILE:-$HERE/model-settings-hosted.yml}"; ENV_FILE="${ENV_FILE:-<ENV_FILE>}"
AIDER_IMAGE="${AIDER_IMAGE:-aider-benchmark}"; DOCKER="${DOCKER:-docker}"
mkdir -p "$RESULTS_DIR"
INNER="cd /aider && ./benchmark/benchmark.py /results/run --model anthropic/${MODEL_ID} --edit-format whole --tries 2 --threads ${THREADS} --exercises-dir polyglot-subset60 --read-model-settings /cfg/model-settings.yml --new; rc=\$?; echo; echo '=== benchmark.py --stats ==='; ./benchmark/benchmark.py --stats /results/run | tee /results/stats.txt; chown -R $(id -u):$(id -g) /results 2>/dev/null; exit \$rc"
CMD=("$DOCKER" run --rm --network host --memory=12g --memory-swap=12g
  -e AIDER_DOCKER=1 -e AIDER_BENCHMARK_DIR=/benchmarks
  --env-file "$ENV_FILE"
  -v "$(cd "$SUBSET_DIR" && pwd)":/benchmarks/polyglot-subset60:ro
  -v "$(cd "$(dirname "$SETTINGS_FILE")" && pwd)/$(basename "$SETTINGS_FILE")":/cfg/model-settings.yml:ro
  -v "$(cd "$RESULTS_DIR" && pwd)":/results
  "$AIDER_IMAGE" bash -c "$INNER")
printf '%q ' "${CMD[@]}" > "$RESULTS_DIR/command.txt"; echo >> "$RESULTS_DIR/command.txt"
START=$(date +%s)
"${CMD[@]}" 2>&1 | tee "$RESULTS_DIR/run.log"
rc=${PIPESTATUS[0]}
echo "WALL_SECONDS=$(( $(date +%s) - START )) EXIT=$rc" | tee -a "$RESULTS_DIR/run.log"
exit $rc
