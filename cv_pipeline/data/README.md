# Dataset Instructions

Use `cv_pipeline/scripts/download_datasets.sh` after configuring Kaggle credentials.

## Kaggle credentials

1. Copy template and fill in your key:

```bash
mkdir -p ~/.kaggle
cp cv_pipeline/data/kaggle_api_template.json ~/.kaggle/kaggle.json
chmod 600 ~/.kaggle/kaggle.json
```

2. Edit `~/.kaggle/kaggle.json`:

```json
{
  "username": "<KAGGLE-USERNAME>",
  "key": "<KAGGLE-API-KEY>"
}
```

## Datasets used

- `gunhcolab/object-detection-dataset-standard-52card-deck`
- `andy8744/playing-cards-object-detection-dataset`
- `jaypradipshah/the-complete-playing-card-dataset`

## Download

```bash
bash cv_pipeline/scripts/download_datasets.sh
```
