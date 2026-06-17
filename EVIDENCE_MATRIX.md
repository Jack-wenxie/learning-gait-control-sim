# Evidence Matrix

| Evidence item | File | Verification | Status | Notes |
|---|---|---|---|---|
| Environment imports | `scripts/verify.ps1` | imports `mujoco`, `gymnasium`, `stable_baselines3`, `torch` | PASS | Public baseline and manifest artifacts are `artifacts/baseline_metrics.json` and `artifacts/manifest.json` |
| Pinned locomotion asset | `artifacts/manifest.json` | Cassie scene XML SHA256 recorded and checked | PASS | SHA256 `933a401976d2b0fa9ffc0cb4de8aa7c74e86e870191c3f2f8abca45b99938d95` |
| Trajectory/imitation smoke | `artifacts/baseline_metrics.json` | deterministic Cassie smoke rerun equals baseline | PASS | 96 CPU MuJoCo steps, Cassie `nq=35`, `nv=32`, `nu=10` |
| Reward metrics | `artifacts/baseline_metrics.json` | `reward_mean` within golden range | PASS | `reward_mean=0.9964456110606266` |
| Stability metrics | `artifacts/baseline_metrics.json` | fall and NaN rates within golden bounds | PASS | `stability_fall_rate=0.0`, `nan_state_rate=0.0` |
| Golden fixture | `tests/golden/cassie_smoke_expected.json` | verify loads and enforces bounds | PASS | Bounds enforce tracking, reward, fall, NaN, and root-height gates |
| Bad-input sentinel | `scripts/verify.ps1 -ExpectBadInputFail` | missing XML must fail | PASS | `bad_input_sentinel=true` |
| RCA skeleton | `docs/rca/rca-skeleton.md` | file exists and lists expected failure modes | Present | To be updated after failures |
