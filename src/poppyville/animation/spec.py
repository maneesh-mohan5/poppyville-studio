"""Validation and normalization for Poppyville's reusable 2D/2.5D animation instructions.

This module deliberately does not render media. It converts a creative shot brief into a
strict, renderer-friendly contract and fails closed on unknown actions or unsafe timings.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Iterable
import json
from pathlib import Path

CATALOG_PATH = Path(__file__).with_name("catalog.json")


@dataclass(frozen=True)
class AnimationIssue:
    path: str
    message: str
    severity: str = "error"


def load_catalog(path: Path | None = None) -> dict[str, Any]:
    source = path or CATALOG_PATH
    return json.loads(source.read_text(encoding="utf-8"))


def _ids(items: Iterable[Any]) -> set[str]:
    return {str(x) for x in items if isinstance(x, (str, int))}


def validate_animation_spec(episode: dict[str, Any], catalog: dict[str, Any] | None = None) -> list[AnimationIssue]:
    """Validate optional shot.animation blocks; legacy scripts remain valid with no blocks."""
    catalog = catalog or load_catalog()
    actions = set(catalog.get("actions", {}))
    expressions = set(catalog.get("expressions", {}))
    camera_moves = set(catalog.get("camera_moves", {}))
    props = set(catalog.get("props", []))
    moods = set(catalog.get("moods", []))
    transitions = set(catalog.get("transitions", []))
    characters = _ids(episode.get("characters", []))
    issues: list[AnimationIssue] = []
    # Canonical scripts store shots under scenes; a flat shots array is also supported for unit tests/tools.
    shot_records: list[tuple[str, dict[str, Any]]] = []
    if isinstance(episode.get("shots"), list):
        shot_records.extend((f"shots[{i}]", sh) for i, sh in enumerate(episode["shots"]))
    elif isinstance(episode.get("scenes"), list):
        for scene_index, scene in enumerate(episode["scenes"]):
            if not isinstance(scene, dict) or not isinstance(scene.get("shots", []), list):
                issues.append(AnimationIssue(f"scenes[{scene_index}].shots", "must be an array"))
                continue
            shot_records.extend((f"scenes[{scene_index}].shots[{i}]", sh)
                                for i, sh in enumerate(scene.get("shots", [])))
    else:
        return [AnimationIssue("scenes", "must be an array")]

    for base, shot in shot_records:
        if not isinstance(shot, dict):
            issues.append(AnimationIssue(base, "must be an object"))
            continue
        spec = shot.get("animation", {})
        if spec is None:
            continue
        if not isinstance(spec, dict):
            issues.append(AnimationIssue(base + ".animation", "must be an object"))
            continue

        cast = _ids(shot.get("characters", [])) or characters
        for field in ("actions", "beats"):
            entries = spec.get(field, [])
            if not isinstance(entries, list):
                issues.append(AnimationIssue(f"{base}.animation.{field}", "must be an array"))
                continue
            for ai, entry in enumerate(entries):
                p = f"{base}.animation.{field}[{ai}]"
                if not isinstance(entry, dict):
                    issues.append(AnimationIssue(p, "must be an object"))
                    continue
                actor = entry.get("character")
                if actor and actor not in cast:
                    issues.append(AnimationIssue(p + ".character", f"{actor!r} is not in this shot's cast"))
                action = entry.get("action")
                if action and action not in actions:
                    issues.append(AnimationIssue(p + ".action", f"unknown action {action!r}"))
                expression = entry.get("expression")
                if expression and expression not in expressions:
                    issues.append(AnimationIssue(p + ".expression", f"unknown expression {expression!r}"))
                prop = entry.get("prop")
                if prop and prop not in props:
                    issues.append(AnimationIssue(p + ".prop", f"unknown prop {prop!r}"))
                start, end = entry.get("start"), entry.get("end")
                if start is not None and (not isinstance(start, (int, float)) or start < 0):
                    issues.append(AnimationIssue(p + ".start", "must be a non-negative number"))
                if end is not None and (not isinstance(end, (int, float)) or end <= 0):
                    issues.append(AnimationIssue(p + ".end", "must be a positive number"))
                if start is not None and end is not None and end <= start:
                    issues.append(AnimationIssue(p, "end must be greater than start"))
                duration = shot.get("duration_seconds")
                if duration is None and shot.get("start") is not None and shot.get("end") is not None:
                    duration = float(shot["end"]) - float(shot["start"])
                if duration is not None and end is not None and end > duration + 0.001:
                    issues.append(AnimationIssue(p + ".end", "animation event extends beyond shot duration"))

        camera = spec.get("camera", {})
        if camera:
            if not isinstance(camera, dict):
                issues.append(AnimationIssue(base + ".animation.camera", "must be an object"))
            else:
                move = camera.get("move")
                if move and move not in camera_moves:
                    issues.append(AnimationIssue(base + ".animation.camera.move", f"unknown camera move {move!r}"))

        if "mood" in spec and spec["mood"] not in moods:
            issues.append(AnimationIssue(base + ".animation.mood", f"unknown mood {spec['mood']!r}"))
        if "transition" in spec and spec["transition"] not in transitions:
            issues.append(AnimationIssue(base + ".animation.transition", f"unknown transition {spec['transition']!r}"))

    return issues


def normalize_animation_spec(episode: dict[str, Any], catalog: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return a copy with predictable animation defaults for downstream renderers."""
    catalog = catalog or load_catalog()
    issues = validate_animation_spec(episode, catalog)
    errors = [asdict(i) for i in issues if i.severity == "error"]
    if errors:
        raise ValueError("Invalid animation specification: " + json.dumps(errors, ensure_ascii=False))

    result = json.loads(json.dumps(episode))
    shots = result.get("shots", [])
    if not shots:
        shots = [shot for scene in result.get("scenes", []) for shot in scene.get("shots", [])]
    for shot in shots:
        animation = shot.setdefault("animation", {})
        animation.setdefault("actions", [])
        animation.setdefault("beats", [])
        animation.setdefault("camera", {"move": "static"})
        animation.setdefault("mood", "warm_playful")
        animation.setdefault("transition", "cut")
    return result
