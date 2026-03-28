# RL Agent

Reinforcement learning subsystem for count-aware blackjack policy optimization.

## Train PPO with curriculum

```bash
python -m rl_agent.training.train --config rl_agent/config.yaml
```

- Phase 1: reduced observation (`player_total`, `dealer_upcard`)
- Phase 2: full observation with true count and split/soft flags

Checkpoints are written under `rl_agent/models/`, and final model is saved as `best_model.zip`.

## Evaluate

Evaluation is run at the end of training and reports win-rate + EV delta versus baseline strategy.
