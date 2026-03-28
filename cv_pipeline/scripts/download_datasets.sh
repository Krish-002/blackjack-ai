#!/usr/bin/env bash
set -euo pipefail

RAW_DIR="cv_pipeline/data/raw"
mkdir -p "${RAW_DIR}"

if [[ -z "${KAGGLE_USERNAME:-}" || -z "${KAGGLE_KEY:-}" ]]; then
  echo "KAGGLE_USERNAME/KAGGLE_KEY not set." >&2
  echo "Create ~/.kaggle/kaggle.json from cv_pipeline/data/kaggle_api_template.json" >&2
  exit 1
fi

kaggle datasets download -d gunhcolab/object-detection-dataset-standard-52card-deck -p "${RAW_DIR}" --unzip
kaggle datasets download -d andy8744/playing-cards-object-detection-dataset -p "${RAW_DIR}" --unzip
kaggle datasets download -d jaypradipshah/the-complete-playing-card-dataset -p "${RAW_DIR}" --unzip

echo "Datasets downloaded and unzipped under ${RAW_DIR}"
