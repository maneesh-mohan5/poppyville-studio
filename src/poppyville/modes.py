"""Content modes (WORKING): every script belongs to one mode, and the mode decides which checks it gets.

- `kids_family` is the original Poppyville children's show. Scripts without a `content_mode` field are treated as
  kids_family, so every existing script keeps exactly the checks it had before.
- `general_explainer` is the additive general-audience mode (explainers, true stories, quizzes).
See config/content-modes.json and docs/general-audience-mode-spec.md.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .io_utils import load_json
from .paths import path
from .quality_control import Report, validate_episode

KIDS = "kids_family"
GENERAL = "general_explainer"


def load_modes(root: Path | None = None) -> dict[str, Any]:
    return load_json((root / "config/content-modes.json") if root else path("config", "content-modes.json"))


def mode_of(script: dict[str, Any], modes: dict[str, Any]) -> str:
    """The script's content mode; scripts written before modes existed are kids_family."""
    return script.get("content_mode", modes.get("default_mode", KIDS))


def validate_script(script: dict[str, Any], root: Path | None = None, research: dict[str, Any] | None = None) -> Report:
    """Run the right checks for the script's mode. Kids scripts go to the unchanged story validator."""
    from . import config
    from .general import validate_explainer

    modes = load_modes(root)
    mode = mode_of(script, modes)
    if mode == KIDS:
        return validate_episode(script, config.load_character_bible(root), config.load_locations(root),
                                config.load_rules(root))
    if mode == GENERAL:
        return validate_explainer(script, modes["modes"][GENERAL], kids_cast_names(config.load_character_bible(root)),
                                  research)
    rep = Report(script.get("video_id") or script.get("episode_id") or "script")
    rep.error("E_MODE_UNKNOWN", f"unknown content_mode {mode!r}; expected one of {sorted(modes['modes'])}")
    return rep


def kids_cast_names(bible: dict[str, Any]) -> list[str]:
    """Names of the children's-show cast, which the general mode must not use unless the owner decides otherwise."""
    names = []
    for cid, c in bible.get("characters", {}).items():
        names.append(c.get("name", cid) if isinstance(c, dict) else cid)
    return names
