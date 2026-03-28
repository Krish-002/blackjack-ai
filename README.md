# Vision-Based Blackjack Strategic Assistant

This monorepo contains two decoupled Python components:

- `cv_pipeline/`: computer-vision pipeline for card detection/tracking and real-time blackjack advice overlays.
- `rl_agent/`: reinforcement learning environment and PPO training flow for blackjack decisioning.
- `common/`: shared card/hand models and strategy tables used by both components.

## Install

```bash
make install-cv
make install-rl
```

Or install both:

```bash
make install
```

## Run CV assistant (video file input)

```bash
make run SOURCE=path/to/video.mp4
```

This writes `cv_pipeline/output/annotated_output.mp4`.

## Train RL agent

```bash
make train-rl
```

## Test

```bash
make test
```

## Notes

- No web server is scaffolded; UI output is OpenCV-rendered video annotations.
- You must provide local Kaggle credentials and datasets for CV training.
- Dataset slugs currently wired in scripts:
  - `gunhcolab/object-detection-dataset-standard-52card-deck`
  - `andy8744/playing-cards-object-detection-dataset`
  - `jaypradipshah/the-complete-playing-card-dataset`
