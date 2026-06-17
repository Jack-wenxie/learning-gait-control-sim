# Dataset Card

## Asset

- Name: MuJoCo Menagerie Cassie scene
- Logical path: `mujoco_menagerie/agility_cassie/scene.xml`
- Use: deterministic Day-1 locomotion-control smoke

## Required Local Assets

- MuJoCo Menagerie
- MyoSuite
- LocoMuJoCo

Set `LGCS_ASSET_ROOT` to the directory containing those three prepared asset
repositories.

## Download Policy

No runtime download is required for Day-1. The assets above were prepared before execution and are only read by this repository.

## Limitations

The Day-1 fixture is a short MuJoCo simulation smoke. It does not include external motion-capture trajectories or trained policies.
