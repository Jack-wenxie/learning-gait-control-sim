from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from .assets import CASSIE_XML, collect_asset_manifest, load_mujoco_model_ascii_safe


def _target_ctrl(step: int, nu: int, limit: np.ndarray) -> np.ndarray:
    phase = 2.0 * math.pi * step / 32.0
    offsets = np.linspace(0.0, math.pi, nu, endpoint=False)
    return 0.06 * limit * np.sin(phase + offsets)


def _policy_ctrl(step: int, nu: int, limit: np.ndarray) -> np.ndarray:
    target = _target_ctrl(step, nu, limit)
    phase = 2.0 * math.pi * step / 32.0
    offsets = np.linspace(0.0, math.pi, nu, endpoint=False)
    correction = 0.01 * limit * np.cos(phase + offsets)
    return 0.85 * target + correction


def run_cassie_smoke(steps: int = 96) -> dict[str, Any]:
    import mujoco

    model = load_mujoco_model_ascii_safe(CASSIE_XML)
    data = mujoco.MjData(model)
    mujoco.mj_resetData(model, data)

    if model.nu <= 0:
        raise RuntimeError("Selected MuJoCo model has no actuators.")

    ctrl_limit = np.ones(model.nu, dtype=float)
    if model.actuator_ctrllimited.size:
        limited = np.asarray(model.actuator_ctrllimited, dtype=bool)
        ranges = np.asarray(model.actuator_ctrlrange, dtype=float)
        half_ranges = np.min(np.abs(ranges), axis=1)
        ctrl_limit = np.where(limited, np.maximum(half_ranges, 1.0), 1.0)
    ctrl_limit = np.clip(ctrl_limit, 0.25, 2.0)

    dt = float(model.opt.timestep)
    root_x0 = float(data.qpos[0]) if model.nq > 0 else 0.0
    prev_x = root_x0

    rewards = []
    tracking_errors = []
    heights = []
    forward_velocities = []
    fall_count = 0
    nan_count = 0

    for step in range(steps):
        target = _target_ctrl(step, model.nu, ctrl_limit)
        ctrl = _policy_ctrl(step, model.nu, ctrl_limit)
        data.ctrl[:] = ctrl
        mujoco.mj_step(model, data)

        qpos = np.asarray(data.qpos, dtype=float)
        if not np.all(np.isfinite(qpos)):
            nan_count += 1

        root_x = float(qpos[0]) if model.nq > 0 else 0.0
        root_height = float(qpos[2]) if model.nq > 2 else 0.0
        heights.append(root_height)

        forward_velocity = (root_x - prev_x) / dt if dt > 0 else 0.0
        prev_x = root_x
        forward_velocities.append(float(forward_velocity))

        tracking_rmse = float(np.sqrt(np.mean((ctrl - target) ** 2)))
        tracking_errors.append(tracking_rmse)

        fallen = (not np.isfinite(root_height)) or root_height < 0.2 or root_height > 3.0
        if fallen:
            fall_count += 1

        ctrl_cost = float(np.mean(ctrl**2))
        reward = (1.0 if not fallen else 0.0) + 0.2 * forward_velocity - 0.01 * ctrl_cost - 0.1 * tracking_rmse
        rewards.append(float(reward))

    height_arr = np.asarray(heights, dtype=float)
    reward_arr = np.asarray(rewards, dtype=float)
    tracking_arr = np.asarray(tracking_errors, dtype=float)
    fwd_arr = np.asarray(forward_velocities, dtype=float)

    return {
        "schema_version": "lgcs.smoke.v1",
        "asset_name": "mujoco_menagerie/agility_cassie/scene.xml",
        "asset_path": "mujoco_menagerie/agility_cassie/scene.xml",
        "episode_steps": int(steps),
        "model_nq": int(model.nq),
        "model_nv": int(model.nv),
        "model_nu": int(model.nu),
        "model_nbody": int(model.nbody),
        "timestep_s": dt,
        "duration_s": float(steps * dt),
        "reward_mean": float(np.mean(reward_arr)),
        "reward_min": float(np.min(reward_arr)),
        "trajectory_tracking_rmse_ctrl_mean": float(np.mean(tracking_arr)),
        "trajectory_tracking_rmse_ctrl_max": float(np.max(tracking_arr)),
        "stability_fall_rate": float(fall_count / steps),
        "nan_state_rate": float(nan_count / steps),
        "root_height_min_m": float(np.min(height_arr)),
        "root_height_max_m": float(np.max(height_arr)),
        "forward_displacement_m": float(prev_x - root_x0),
        "forward_velocity_mean_mps": float(np.mean(fwd_arr)),
        "ctrl_policy": "0.85 * sinusoidal imitation template + deterministic phase correction",
        "claim_boundary": "deterministic CPU smoke only; not a trained controller",
    }


def write_outputs(repo_root: Path) -> dict[str, Any]:
    artifacts = repo_root / "artifacts"
    golden = repo_root / "tests" / "golden"
    artifacts.mkdir(parents=True, exist_ok=True)
    golden.mkdir(parents=True, exist_ok=True)

    metrics = run_cassie_smoke()
    manifest = {
        "schema_version": "lgcs.manifest.v1",
        "generated_by": "lgcs.smoke.write_outputs",
        "assets": collect_asset_manifest(),
        "outputs": {
            "baseline_metrics": "artifacts/baseline_metrics.json",
            "golden_fixture": "tests/golden/cassie_smoke_expected.json",
        },
    }

    expected = {
        "schema_version": "lgcs.golden.v1",
        "asset_name": metrics["asset_name"],
        "episode_steps": metrics["episode_steps"],
        "model_nu": metrics["model_nu"],
        "max_stability_fall_rate": 0.05,
        "max_nan_state_rate": 0.0,
        "tracking_rmse_ctrl_mean_range": [0.0, 0.25],
        "reward_mean_range": [0.5, 1.5],
        "root_height_min_m_at_least": 0.2,
    }

    (artifacts / "baseline_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (artifacts / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (golden / "cassie_smoke_expected.json").write_text(
        json.dumps(expected, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return {"metrics": metrics, "manifest": manifest, "expected": expected}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    outputs = write_outputs(args.repo_root)
    print(json.dumps(outputs["metrics"], indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
