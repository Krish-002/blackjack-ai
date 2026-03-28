#!/usr/bin/env bash
set -euo pipefail
SOURCE_PATH="${1:-}"
if [[ -z "${SOURCE_PATH}" ]]; then
  echo "Usage: $0 path/to/video.mp4" >&2
  exit 1
fi
python -m cv_pipeline.pipeline.session --source "${SOURCE_PATH}" --config cv_pipeline/config.yaml
