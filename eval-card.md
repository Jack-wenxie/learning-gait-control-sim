# Eval Card

## Task

Run a deterministic Cassie MuJoCo smoke with a sinusoidal imitation-template control policy and compute tracking, reward, and stability metrics.

## Metrics

- `trajectory_tracking_rmse_ctrl_mean`
- `reward_mean`
- `stability_fall_rate`
- `nan_state_rate`
- `root_height_min_m`
- `forward_displacement_m`

## Acceptance Gate

`scripts/verify.ps1 -ExpectBadInputFail` must pass. It checks package imports, asset loading, baseline reproducibility, golden bounds, manifest SHA256, and missing-asset sentinel behavior.

## Claim Boundary

This evaluation demonstrates executable simulation and verification infrastructure. It is not a benchmarked reinforcement-learning policy.
