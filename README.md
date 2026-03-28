# Vision-Based Blackjack Strategic Assistant

Monorepo with two decoupled components:

- `cv_pipeline/`: real-time blackjack table perception + strategy overlays.
- `rl_agent/`: custom Gymnasium blackjack environment + PPO training.
- `common/`: shared domain types and strategy tables.

## Quickstart

```bash
make install
make test
```

## Entry points

- CV run: `make run SOURCE=path/to/video.mp4`
- RL training: `make train-rl`
