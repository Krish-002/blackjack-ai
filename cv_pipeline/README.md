# CV Pipeline

Computer vision subsystem for blackjack card detection, tracking, counting, and advice overlays.

## 1) Download datasets

```bash
bash cv_pipeline/scripts/download_datasets.sh
```

## 2) Prepare/train model

```bash
bash cv_pipeline/scripts/run_training.sh
```

The prep step generates `cv_pipeline/data/splits/data.yaml` for Ultralytics.

## 3) Run assistant on a video file

```bash
bash cv_pipeline/scripts/run_assistant.sh path/to/video.mp4
```

Output video is saved to:

- `cv_pipeline/output/annotated_output.mp4`
