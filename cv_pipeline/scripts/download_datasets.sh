#!/usr/bin/env bash
set -euo pipefail

# Placeholder slugs; replace with concrete Kaggle owner/dataset values.
kaggle datasets download -d complete-playing-card-dataset -p cv_pipeline/data/raw
kaggle datasets download -d playing-cards-object-detection -p cv_pipeline/data/raw
kaggle datasets download -d standard-52-card-deck-dataset -p cv_pipeline/data/raw
