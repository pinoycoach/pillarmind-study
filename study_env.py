"""Controlled bridge to the public PillarMind math core (`resolver/` and `yinde/`).

Configures `PUBLIC_REPO` via `PILLARMIND_PUBLIC_REPO` (falling back to the local
worktree path when unset), keeps private `experiments/` ahead of `PUBLIC_REPO`
on `sys.path` so public modules cannot shadow private ones, and exposes
`engine_provenance()` for reproducible sealed manifests.
"""
from __future__ import annotations

import hashlib
import os
import pathlib
import subprocess
import sys

STUDY_ROOT = pathlib.Path(__file__).resolve().parent
EXPERIMENTS_DIR = STUDY_ROOT / "experiments"
_DEFAULT_PUBLIC_REPO = pathlib.Path(
    r"c:\Users\PhiKi\Downloads\pillarmind-kimi\.claude\worktrees\energy-exchange"
)

PUBLIC_REPO = pathlib.Path(
    os.environ.get("PILLARMIND_PUBLIC_REPO", str(_DEFAULT_PUBLIC_REPO))
).resolve()

if not PUBLIC_REPO.is_dir():
    raise RuntimeError(f"Expected public worktree not found: {PUBLIC_REPO}")

# Keep private experiments directory ahead of PUBLIC_REPO so nothing shadows local modules.
for _path in (str(PUBLIC_REPO), str(EXPERIMENTS_DIR)):
    if _path in sys.path:
        sys.path.remove(_path)
sys.path.insert(0, str(PUBLIC_REPO))
sys.path.insert(0, str(EXPERIMENTS_DIR))


def _sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def engine_provenance() -> dict:
    """Return full commit, dirty state, and SHA-256 hashes of core resolver/yinde files."""
    try:
        commit = subprocess.check_output(
            ["git", "-C", str(PUBLIC_REPO), "rev-parse", "HEAD"],
            text=True,
            encoding="utf-8",
        ).strip()
        dirty_out = subprocess.check_output(
            ["git", "-C", str(PUBLIC_REPO), "status", "--porcelain", "--", "resolver", "yinde"],
            text=True,
            encoding="utf-8",
        ).strip()
        dirty = bool(dirty_out)
    except Exception:
        commit = "unknown"
        dirty = True

    file_hashes: dict[str, str] = {}
    for folder in ("resolver", "yinde"):
        target = PUBLIC_REPO / folder
        if target.is_dir():
            for p in sorted(target.glob("*.py")):
                rel = f"{folder}/{p.name}"
                file_hashes[rel] = _sha256_file(p)

    return {
        "python_version": sys.version.split()[0],
        "engine_commit": commit,
        "engine_dirty": dirty,
        "module_sha256": file_hashes,
    }
