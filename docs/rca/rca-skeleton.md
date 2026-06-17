# RCA Skeleton

## Failure Mode: MuJoCo XML path encoding

- Symptom: absolute XML paths with non-ASCII characters can fail in MuJoCo's
  C-level parser on some Windows setups.
- Detection: direct `MjModel.from_xml_path(<absolute path>)` fails while `chdir(asset_dir)` plus `scene.xml` passes.
- Mitigation: `load_mujoco_model_ascii_safe()`.
- Caveat: this helper changes process cwd and is only safe for the current single-threaded smoke.

## Failure Mode: API drift

- Symptom: package imports pass but simulation or actuator fields change.
- Detection: `scripts/verify.ps1` checks model dimensions and deterministic rerun metrics.
- Mitigation: pin the local venv and update golden only after reviewer accepts the change.

## Failure Mode: Fake green

- Symptom: verify passes without real asset load or bad input branch.
- Detection: manifest SHA256 and `-ExpectBadInputFail`.
- Mitigation: keep missing-XML sentinel mandatory during closeout.

## Failure Mode: CPU training too slow

- Symptom: Day-1 tries to train an RL policy instead of verifying infrastructure.
- Detection: no training loop is required in the Day-1 gate.
- Mitigation: stage-2 training is separate from this smoke checkpoint.

## Failure Mode: Local interpreter resolution

- Symptom: the verification script uses the wrong Python environment and
  misses MuJoCo or control packages.
- Detection: package import checks fail before the smoke simulation starts.
- Mitigation: set `LGCS_PYTHON` or place the intended Python first on `PATH`.
- Regression evidence: `scripts\generate_baseline.ps1` and
  `scripts\verify.ps1 -ExpectBadInputFail` pass with the configured
  environment.
