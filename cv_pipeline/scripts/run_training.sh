#!/usr/bin/env bash
set -euo pipefail
python -m cv_pipeline.detection.dataset_prep --raw-root cv_pipeline/data/raw --processed-root cv_pipeline/data/processed --split-root cv_pipeline/data/splits
python -m cv_pipeline.detection.train --config cv_pipeline/config.yaml
