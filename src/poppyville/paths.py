"""Repository path helpers."""
from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    """Repository root (override with the POPPYVILLE_ROOT environment variable)."""
    env = os.environ.get("POPPYVILLE_ROOT")
    if env:
        return Path(env).resolve()
    return Path(__file__).resolve().parents[2]


def path(*parts: str) -> Path:
    return repo_root().joinpath(*parts)
