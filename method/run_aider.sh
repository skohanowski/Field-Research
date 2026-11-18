#!/usr/bin/env bash
# Run the 60-exercise aider polyglot subset (10 exercises per language, whole-file edit format, 2 tries, 4 threads)
# against a running OpenAI-compatible server, inside the aider benchmark container.
#
#   MODEL_ID=local-flash-next-iq3 PORT=8400 run_aider.sh
#
# Environment variables (defaults in brackets):
#   MODEL_ID       model name served ("openai/<MODEL_ID>" is passed to aider)     [local-flash-next-iq3]
#   PORT           server port                                                     [8400]
#   BASE_HOST      server host                                                     [localhost]
#   SUBSET_DIR     directory holding the 60-exercise subset (language/exercises/practice/<name>)  [./polyglot-subset60]
#   SETTINGS_FILE  aider model settings (a per-arm file is kept in each run's artifacts/)    [none; required]
#   RESULTS_DIR    output directory (mounted as /results; benchmark writes /results/run)  [./aider-$MODEL_ID]
#   AIDER_IMAGE    container image containing the aider benchmark harness         [aider-benchmark]
#   THREADS        benchmark threads                                               [4]
#   DOCKER         docker command                                                  [docker]
# The 60 exercise names are listed in aider-subset60.txt next to this script. Benchmark harness commit in the runs: 5dc9490.
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODEL_ID="${MODEL_ID:-local-flash-next-iq3}"; PORT="${PORT:-8400}"; BASE_HOST="${BASE_HOST:-localhost}"
SUBSET_DIR="${SUBSET_DIR:-./polyglot-subset60}"; SETTINGS_FILE="${SETTINGS_FILE:?SETTINGS_FILE=path of the aider model settings file}"
RESULTS_DIR="${RESULTS_DIR:-./aider-$MODEL_ID}"; AIDER_IMAGE="${AIDER_IMAGE:-aider-benchmark}"
THREADS="${THREADS:-4}"; DOCKER="${DOCKER:-docker}"
n=$(find "$SUBSET_DIR" -mindepth 4 -maxdepth 4 -type d -path '*/exercises/practice/*' | wc -l)
[ "$n" = 60 ] || { echo "ERROR: subset has $n exercises, expected 60" >&2; exit 2; }
mkdir -p "$RESULTS_DIR"
INNER="cd /aider && ./benchmark/benchmark.py /results/run --model openai/${MODEL_ID} --edit-format whole --tries 2 --threads ${THREADS} --exercises-dir polyglot-subset60 --read-model-settings /cfg/model-settings.yml --new; rc=\$?; echo; echo '=== benchmark.py --stats ==='; ./benchmark/benchmark.py --stats /results/run | tee /results/stats.txt; chown -R $(id -u):$(id -g) /results 2>/dev/null; exit \$rc"
CMD=("$DOCKER" run --rm --network host --memory=12g --memory-swap=12g
  -e AIDER_DOCKER=1 -e AIDER_BENCHMARK_DIR=/benchmarks
  -e "OPENAI_API_BASE=http://${BASE_HOST}:${PORT}/v1" -e OPENAI_API_KEY=local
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
