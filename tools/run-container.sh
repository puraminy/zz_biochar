#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMAGE="lemon-balm-corrosion-reproducibility:latest"
mkdir -p "$ROOT/results"
exec docker run --rm --pull=never --gpus all --network research-mlflow_default \
  --user "$(id -u):$(id -g)" \
  -e MLFLOW_TRACKING_URI=http://research-mlflow-mlflow-1:5000 \
  -v "$ROOT:/work/repo:ro" -v "$ROOT/results:/work/results:rw" \
  -v "$ROOT/tools:/work/tools:ro" -w /work/repo --entrypoint /opt/conda/bin/python "$IMAGE" \
  /work/tools/benchmark.py "$@"
