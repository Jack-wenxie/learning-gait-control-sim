from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path
from typing import Any

from .assets import ASSET_DIRS, CASSIE_XML, collect_asset_manifest, load_mujoco_model_ascii_safe
from .smoke import run_cassie_smoke


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise AssertionError(f"Missing required JSON: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _assert_range(name: str, value: float, lo: float, hi: float) -> None:
    if not (lo <= value <= hi):
        raise AssertionError(f"{name}={value} outside [{lo}, {hi}]")


def verify(repo_root: Path, expect_bad_input_fail: bool = False) -> dict[str, Any]:
    for package in ["mujoco", "gymnasium", "stable_baselines3", "torch"]:
        importlib.import_module(package)

    missing_assets = [name for name, path in ASSET_DIRS.items() if not path.exists()]
    if missing_assets:
        raise AssertionError(f"Missing required locomotion assets: {missing_assets}")

    model = load_mujoco_model_ascii_safe(CASSIE_XML)
    if model.nu != 10:
        raise AssertionError(f"Unexpected Cassie actuator count: {model.nu}")

    metrics = run_cassie_smoke()
    baseline = _load_json(repo_root / "artifacts" / "baseline_metrics.json")
    manifest = _load_json(repo_root / "artifacts" / "manifest.json")
    expected = _load_json(repo_root / "tests" / "golden" / "cassie_smoke_expected.json")

    if baseline["schema_version"] != "lgcs.smoke.v1":
        raise AssertionError("baseline schema mismatch")
    if manifest["schema_version"] != "lgcs.manifest.v1":
        raise AssertionError("manifest schema mismatch")
    if expected["schema_version"] != "lgcs.golden.v1":
        raise AssertionError("golden schema mismatch")

    for key in ["episode_steps", "model_nu", "model_nq", "model_nv", "asset_name"]:
        if metrics[key] != baseline[key]:
            raise AssertionError(f"Rerun mismatch for {key}: {metrics[key]} != {baseline[key]}")

    for key in [
        "reward_mean",
        "trajectory_tracking_rmse_ctrl_mean",
        "stability_fall_rate",
        "nan_state_rate",
        "root_height_min_m",
        "root_height_max_m",
    ]:
        if abs(float(metrics[key]) - float(baseline[key])) > 1e-12:
            raise AssertionError(f"Rerun numeric mismatch for {key}: {metrics[key]} != {baseline[key]}")

    _assert_range(
        "trajectory_tracking_rmse_ctrl_mean",
        float(metrics["trajectory_tracking_rmse_ctrl_mean"]),
        float(expected["tracking_rmse_ctrl_mean_range"][0]),
        float(expected["tracking_rmse_ctrl_mean_range"][1]),
    )
    _assert_range(
        "reward_mean",
        float(metrics["reward_mean"]),
        float(expected["reward_mean_range"][0]),
        float(expected["reward_mean_range"][1]),
    )
    if float(metrics["stability_fall_rate"]) > float(expected["max_stability_fall_rate"]):
        raise AssertionError("fall rate exceeds golden bound")
    if float(metrics["nan_state_rate"]) > float(expected["max_nan_state_rate"]):
        raise AssertionError("nan state rate exceeds golden bound")
    if float(metrics["root_height_min_m"]) < float(expected["root_height_min_m_at_least"]):
        raise AssertionError("root height crossed fall threshold")

    asset_manifest = collect_asset_manifest()
    cassie_sha = asset_manifest["cassie_scene_xml"]["sha256"]
    recorded_sha = manifest["assets"]["cassie_scene_xml"]["sha256"]
    if not cassie_sha or cassie_sha != recorded_sha:
        raise AssertionError("Cassie XML SHA256 mismatch")

    if expect_bad_input_fail:
        try:
            load_mujoco_model_ascii_safe(repo_root / "missing" / "scene.xml")
        except FileNotFoundError:
            bad_input_sentinel = True
        else:
            raise AssertionError("bad-input sentinel did not fail on missing XML")
    else:
        bad_input_sentinel = None

    return {
        "status": "PASS",
        "env_imports": ["mujoco", "gymnasium", "stable_baselines3", "torch"],
        "asset_xml_load": "mujoco_menagerie/agility_cassie/scene.xml",
        "baseline_checked": "artifacts/baseline_metrics.json",
        "manifest_checked": "artifacts/manifest.json",
        "bad_input_sentinel": bad_input_sentinel,
        "metrics": metrics,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--expect-bad-input-fail", action="store_true")
    args = parser.parse_args()
    result = verify(args.repo_root, args.expect_bad_input_fail)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
