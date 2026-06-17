from __future__ import annotations

import hashlib
import os
from pathlib import Path
from typing import Any


DEFAULT_ASSET_ROOT = Path(
    os.environ.get(
        "LGCS_ASSET_ROOT",
        "external/locomotion-assets",
    )
)

ASSET_DIRS = {
    "mujoco_menagerie": DEFAULT_ASSET_ROOT / "mujoco_menagerie",
    "myosuite": DEFAULT_ASSET_ROOT / "myosuite",
    "loco-mujoco": DEFAULT_ASSET_ROOT / "loco-mujoco",
}

CASSIE_DIR = ASSET_DIRS["mujoco_menagerie"] / "agility_cassie"
CASSIE_XML = CASSIE_DIR / "scene.xml"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(path: Path) -> str | None:
    head = path / ".git" / "HEAD"
    if not head.exists():
        return None
    text = head.read_text(encoding="utf-8", errors="replace").strip()
    if text.startswith("ref: "):
        ref = path / ".git" / text[5:].strip()
        if ref.exists():
            return ref.read_text(encoding="utf-8", errors="replace").strip()
    return text or None


def collect_asset_manifest() -> dict[str, Any]:
    assets: dict[str, Any] = {}
    for name, path in ASSET_DIRS.items():
        top_level = []
        if path.exists():
            top_level = sorted(
                p.name for p in path.iterdir() if not p.name.startswith(".") and p.suffix.lower() != ".md"
            )[:40]
        assets[name] = {
            "path": name,
            "exists": path.exists(),
            "git_head": git_head(path),
            "top_level_sample": top_level,
        }

    assets["cassie_scene_xml"] = {
        "path": "mujoco_menagerie/agility_cassie/scene.xml",
        "exists": CASSIE_XML.exists(),
        "sha256": sha256_file(CASSIE_XML) if CASSIE_XML.exists() else None,
    }
    return assets


def load_mujoco_model_ascii_safe(xml_path: Path):
    """Load MuJoCo XML through an ASCII filename after chdir.

    On this Windows machine MuJoCo's C-level parser fails on absolute paths that
    contain Chinese characters, even when pathlib can open the file. Changing to
    the asset directory and passing only "scene.xml" keeps includes relative and
    makes the load deterministic.
    """
    import mujoco

    if not xml_path.exists():
        raise FileNotFoundError(str(xml_path))

    old_cwd = Path.cwd()
    try:
        os.chdir(xml_path.parent)
        return mujoco.MjModel.from_xml_path(xml_path.name)
    finally:
        os.chdir(old_cwd)
