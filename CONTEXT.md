# CONTEXT

## Decision

Use `mujoco_menagerie/agility_cassie/scene.xml` as the Day-1 locomotion fixture.

## Why

Cassie is a biped locomotion asset already present in the prepared local locomotion-assets cache. It gives a concrete MuJoCo control surface without pulling new data, Docker images, or GPU dependencies.

## Implementation Notes

MuJoCo can load this asset when the process changes into the asset directory and passes the ASCII filename `scene.xml`. Direct absolute paths containing Chinese characters fail in MuJoCo's C-level XML parser on this machine, so `src/lgcs/assets.py` uses an ASCII-safe load helper.

The helper uses `os.chdir`, which is process-global and not thread-safe. This is acceptable for the current single-threaded deterministic smoke and should be revisited before parallel simulation workers are added.

## Evidence Boundary

Metrics in this repository prove that the local environment, asset, simulation step, tracking metric, reward metric, stability gate, manifest, and bad-input sentinel work. They do not claim a trained controller.
