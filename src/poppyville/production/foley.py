"""Foley library (WORKING): real dog, cat and people sounds the music code cannot fake.

Sounds live in assets/audio/foley/ (audio stays out of git); assets/audio/foley/manifest.json (in git) records, for
each file, its tags, licence, source and checksum. Only licences in ALLOWED are accepted: CC0 (for example
freesound.org with the "Creative Commons 0" filter) or sounds the owner recorded. `foley-add` converts a file to
48 kHz mono WAV with ffmpeg and records it; the production run then picks sounds by tag automatically.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any

ALLOWED = {"CC0", "owner-recorded"}
RATE = 48000


class FoleyError(RuntimeError):
    pass


def library_dir(root: Path) -> Path:
    return root / "assets" / "audio" / "foley"


def load_manifest(root: Path) -> dict[str, Any]:
    p = library_dir(root) / "manifest.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"sounds": []}


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "sound"


def add_sound(root: Path, src: Path, tags: list[str], licence: str, source: str, author: str = "") -> dict[str, Any]:
    if licence not in ALLOWED:
        raise FoleyError(f"licence '{licence}' not accepted; use one of {sorted(ALLOWED)} (CC0 needs no attribution)")
    if licence == "CC0" and not source.startswith("http"):
        raise FoleyError("give the page URL the CC0 sound came from, so the licence can be checked later")
    if not src.is_file():
        raise FoleyError(f"{src} not found")
    if not shutil.which("ffmpeg"):
        raise FoleyError("ffmpeg is needed to convert sounds")
    tags = [t.strip().lower() for t in tags if t.strip()]
    if not tags:
        raise FoleyError("give at least one tag, e.g. woof,bark")
    lib = library_dir(root)
    lib.mkdir(parents=True, exist_ok=True)
    dest = lib / f"{_slug(tags[0])}-{hashlib.sha256(src.read_bytes()).hexdigest()[:8]}.wav"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ac", "1", "-ar", str(RATE), "-sample_fmt", "s16",
                        "-t", "6", str(dest)], capture_output=True, text=True)
    if r.returncode != 0:
        raise FoleyError(f"could not convert: {r.stderr[:200]}")
    entry = {"file": dest.name, "tags": tags, "licence": licence, "source": source, "author": author,
             "sha256": hashlib.sha256(dest.read_bytes()).hexdigest()}
    m = load_manifest(root)
    m["sounds"] = [s for s in m["sounds"] if s["file"] != dest.name] + [entry]
    (lib / "manifest.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
    return entry


def find(root: Path, name: str) -> tuple[Path, dict[str, Any]] | None:
    """Best usable sound for an sfx name: tag match, allowed licence, file present and unchanged."""
    low = name.lower()
    for s in load_manifest(root)["sounds"]:
        if s.get("licence") not in ALLOWED or not any(t in low for t in s.get("tags", [])):
            continue
        f = library_dir(root) / s["file"]
        if f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest() == s.get("sha256"):
            return f, s
    return None


def read_samples(path: Path) -> list[float]:
    with wave.open(str(path), "rb") as w:
        if w.getframerate() != RATE or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise FoleyError(f"{path.name} is not 48 kHz mono 16-bit; re-add it with foley-add")
        import array
        a = array.array("h")
        a.frombytes(w.readframes(w.getnframes()))
    return [x / 32768 for x in a]


def needed(root: Path, episodes: list[dict[str, Any]]) -> dict[str, Any]:
    from .audio import sfx_samples
    import random
    want, have = {}, {}
    for ep in episodes:
        for sc in ep["scenes"]:
            for sh in sc["shots"]:
                items = sh.get("sfx") or []
                for n in (items if isinstance(items, list) else [items]):
                    if sfx_samples(str(n), random.Random(0)) is None:
                        hit = find(root, str(n))
                        (have if hit else want).setdefault(str(n), []).append(sh["shot_id"])
    return {"missing": want, "covered": have}
