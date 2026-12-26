"""Read-only bridge to the public PillarMind math core (`resolver/`).

Imports `resolver` directly from the local `pillarmind-kimi` worktree so private
studies and the public site share one verified deterministic calculation engine
without duplicating math code.
"""
from __future__ import annotations

import pathlib
import sys

PUBLIC_REPO = pathlib.Path(r"c:\Users\PhiKi\Downloads\pillarmind-kimi\.claude\worktrees\energy-exchange")
if not PUBLIC_REPO.is_dir():
    raise RuntimeError(f"Expected public worktree not found: {PUBLIC_REPO}")

if str(PUBLIC_REPO) not in sys.path:
    sys.path.insert(0, str(PUBLIC_REPO))
