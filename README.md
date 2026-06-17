# learning-gait-control-sim

Day-1 evidence package for a MuJoCo-based locomotion-control simulation project.

## Scope

This repository is a deterministic CPU smoke, not a trained controller. It uses a pinned local MuJoCo Menagerie Cassie asset to exercise:

- local locomotion asset loading
- imitation-template control generation
- short trajectory-tracking smoke simulation
- reward and stability metrics
- manifest and golden verification gates

## Run

```powershell
.\scripts\generate_baseline.ps1
.\scripts\verify.ps1 -ExpectBadInputFail
```

## Evidence

- `artifacts/baseline_metrics.json`
- `artifacts/manifest.json`
- `tests/golden/cassie_smoke_expected.json`
- `EVIDENCE_MATRIX.md`
- `dataset-card.md`
- `eval-card.md`
- `docs/rca/rca-skeleton.md`

## Boundary

The selected route intentionally avoids GPU training and runtime downloads. Long-horizon reinforcement learning, imitation learning from external trajectories, and public release are stage-2 items.
