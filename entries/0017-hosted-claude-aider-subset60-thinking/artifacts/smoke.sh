#!/usr/bin/env bash
M=$1; D=$2; H=<WORK_DIR>
mkdir -p $D
docker run --rm --network host --memory=12g --memory-swap=12g -e AIDER_DOCKER=1 -e AIDER_BENCHMARK_DIR=/benchmarks -e LITELLM_LOG=DEBUG --env-file <ENV_FILE> \
 -v $H/ex1:/benchmarks/polyglot-subset60:ro -v $H/model-settings-hosted-nothink.yml:/cfg/model-settings.yml:ro -v $D:/results aider-benchmark \
 bash -c "cd /aider && ./benchmark/benchmark.py /results/run --model anthropic/$M --edit-format whole --tries 2 --threads 1 --exercises-dir polyglot-subset60 --read-model-settings /cfg/model-settings.yml --new --verbose; chown -R 1000:1000 /results 2>/dev/null" > $D/smoke.log 2>&1
echo rc=$?
