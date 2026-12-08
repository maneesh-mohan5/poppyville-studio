"""Repository path helpers."""
from __future__ import annotations

import os
from pathlib import Path


def repo_root() -> Path:
    """Repository root (override with the POPPYVILLE_ROOT environment variable)."""
    env = os.environ.get("POPPYVILLE_ROOT")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve().parents[2]
    if (here / "bible").is_dir():
        return here
    cwd = Path.cwd()  # installed without -e: fall back to the folder the command runs in
    for candidate in (cwd, *cwd.parents):
        if (candidate / "bible" / "character-bible.json").is_file():
            return candidate
    return here


def path(*parts: str) -> Path:
    return repo_root().joinpath(*parts)
