"""Loaders for the bible, rules and episode files (the project's machine-readable source of truth)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .io_utils import load_json
from .paths import path


def load_character_bible(root: Path | None = None) -> dict[str, Any]:
    return load_json((root / "bible/character-bible.json") if root else path("bible", "character-bible.json"))


def load_locations(root: Path | None = None) -> dict[str, Any]:
    data = load_json((root / "bible/locations.json") if root else path("bible", "locations.json"))
    return data["locations"]


def load_rules(root: Path | None = None) -> dict[str, Any]:
    return load_json((root / "stories/editorial-rules.json") if root else path("stories", "editorial-rules.json"))


def episode_files(root: Path | None = None) -> list[Path]:
    base = (root / "episodes") if root else path("episodes")
    return sorted(base.glob("episode-*.json"))


def load_episode(file: str | Path) -> dict[str, Any]:
    return load_json(file)


def character_ids(bible: dict[str, Any]) -> list[str]:
    return list(bible["characters"].keys())
