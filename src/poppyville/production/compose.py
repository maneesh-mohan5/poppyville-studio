"""Script -> HyperFrames composition (IMPLEMENTED; rendering verified with placeholder puppets only).

Writes a HyperFrames project: `index.html` (root, audio tracks) plus one scene file per shot in `compositions/`.
Every scene draws its location background, the characters in the shot, mouth movement while a character speaks,
on-screen text and captions, all as a deterministic GSAP timeline (no randomness, no network).

Character art: if an owner-approved puppet exists at `assets/characters/<id>/puppet.svg`, it is used. Otherwise a
clearly labelled PLACEHOLDER shape in the character's colour is drawn and the whole output is a TECH TEST, which
the production runner refuses to call an episode.
"""
from __future__ import annotations

import html
import json
import shutil
from pathlib import Path
from typing import Any

from ..editing import build_captions

W, H = 1080, 1920
ANIMALS: set[str] = set()  # roles drawn with the four-legged placeholder (none in the current cast)


def role_colours(bible: dict[str, Any]) -> dict[str, str]:
    return {k: c.get("colour", "#888888") for k, c in bible["characters"].items()}
BACKDROPS = {  # (top colour, bottom colour, horizon fraction)
    "indoor": ("#FFF4E0", "#C9A27E", 0.66),
    "outdoor": ("#BFE6FA", "#7CC36F", 0.62),
    "mixed": ("#FFE9D6", "#E8C9A0", 0.64),
}


def approved_puppet(root: Path, cid: str) -> Path | None:
    p = root / "assets" / "characters" / cid / "puppet.svg"
    return p if p.is_file() else None


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _local_lines(ep: dict[str, Any], sh: dict[str, Any]) -> list[dict[str, Any]]:
    s0, s1 = float(sh["start"]), float(sh["end"])
    return [{"speaker": c["speaker"], "text": c["text"], "start": round(c["start"] - s0, 3), "end": round(c["end"] - s0, 3)}
            for c in build_captions(ep) if s0 <= c["start"] < s1]


def _puppet_html(cid: str, name: str, x: float, height_pct: int, idx: int, prefix: str, art: Path | None,
                 scale: float = 1.0, col: str = "#888888") -> str:
    h = (300 + 520 * height_pct / 100 if cid not in ANIMALS else 200 + 160 * height_pct / 27) * scale
    w = h * (0.55 if cid not in ANIMALS else 1.3)
    base = f"left:{x - w / 2:.0f}px;bottom:560px;width:{w:.0f}px;height:{h:.0f}px"
    if art is not None:
        return (f'<div id="{prefix}-{cid}" class="pv-char" style="{base}">'
                f'<img id="{prefix}-{cid}-art" src="assets/characters/{cid}/puppet.svg" style="width:100%;height:100%;object-fit:contain"/></div>')
    if cid in ANIMALS:
        body = (f'<div class="pv-abody" style="background:{col}"></div>'
                f'<div id="{prefix}-{cid}-head" class="pv-ahead" style="background:{col}">'
                f'<div class="pv-eye l"></div><div class="pv-eye r"></div>'
                f'<div id="{prefix}-{cid}-mouth" class="pv-mouth"></div></div>')
    else:
        body = (f'<div class="pv-body" style="background:{col}"></div>'
                f'<div id="{prefix}-{cid}-head" class="pv-head">'
                f'<div class="pv-eye l"></div><div class="pv-eye r"></div>'
                f'<div id="{prefix}-{cid}-mouth" class="pv-mouth"></div></div>')
    return (f'<div id="{prefix}-{cid}" class="pv-char" style="{base}">{body}'
            f'<div class="pv-tag" data-layout-ignore>PLACEHOLDER · {_esc(name)}</div></div>')


SCENE_CSS = """
#root{position:absolute;inset:0;overflow:hidden;font-family:Nunito, sans-serif}
.pv-sky{position:absolute;left:0;top:0;width:100%}
.pv-ground{position:absolute;left:0;bottom:0;width:100%}
.pv-char{position:absolute}
.pv-body{position:absolute;left:12%;right:12%;bottom:0;height:62%;border-radius:120px 120px 40px 40px}
.pv-head{position:absolute;left:8%;right:8%;top:0;height:40%;border-radius:50%;background:#F2C9A0}
.pv-abody{position:absolute;left:0;right:22%;bottom:0;height:55%;border-radius:90px}
.pv-ahead{position:absolute;right:0;top:0;width:48%;height:58%;border-radius:50%}
.pv-eye{position:absolute;top:38%;width:13%;height:16%;border-radius:50%;background:#222}
.pv-eye.l{left:28%}.pv-eye.r{right:28%}
.pv-mouth{position:absolute;left:38%;width:24%;top:66%;height:6%;border-radius:0 0 40px 40px;background:#7a2e2e}
.pv-tag{position:absolute;left:-60px;right:-60px;top:-44px;text-align:center;font-size:24px;font-weight:700;color:#444}
.pv-ost{position:absolute;left:130px;right:130px;top:250px;text-align:center;font-size:110px;font-weight:900;line-height:1.05}
.pv-cap{position:absolute;left:130px;right:130px;bottom:240px;text-align:center;font-size:52px;font-weight:800;color:#fff;
  background:rgba(0,0,0,.6);border-radius:28px;padding:16px 24px;line-height:1.2}
.pv-mark{position:absolute;left:130px;right:130px;top:200px;text-align:center;font-size:26px;font-weight:800;color:#E8503A;letter-spacing:1px}
.pv-shot{position:absolute;left:130px;bottom:200px;font-size:22px;color:#555}
"""


def scene_html(ep: dict[str, Any], sh: dict[str, Any], sc: dict[str, Any], bible: dict[str, Any],
               locations: dict[str, Any], root: Path) -> tuple[str, bool]:
    sid = "s" + sh["shot_id"].replace("-", "_")
    dur = round(float(sh["end"]) - float(sh["start"]), 3)
    loc = locations.get(sc.get("location") or ep["location"], {})
    top, bottom, horizon = BACKDROPS.get(loc.get("kind", "indoor"), BACKDROPS["indoor"])
    chars = list(sh.get("characters") or [])
    names = {k: c["name"] for k, c in bible["characters"].items()}
    heights = {k: c.get("relative_height_pct", 50) for k, c in bible["characters"].items()}
    cols = role_colours(bible)
    all_approved = True
    puppets = []
    scale = min(1.0, (3 / max(1, len(chars))) ** 0.6)
    left, right = 140, W - 140  # keep the cast inside the action-safe area
    for i, cid in enumerate(chars):
        x = left + (right - left) * (i + 1) / (len(chars) + 1)
        art = approved_puppet(root, cid)
        all_approved &= art is not None
        puppets.append(_puppet_html(cid, names.get(cid, cid), x, heights.get(cid, 50), i, sid, art, scale, cols.get(cid, "#888888")))
    lines = _local_lines(ep, sh)
    ost = sh.get("on_screen_text")
    ost_text = "  ".join(str(x).split(" (")[0] for x in ost) if isinstance(ost, list) else (str(ost).split(" (")[0] if ost else "")
    caps = "".join(
        f'<div id="{sid}-cap{k}" class="clip pv-cap" data-start="{max(0, ln["start"]):.3f}" '
        f'data-duration="{max(0.2, min(dur, ln["end"]) - max(0, ln["start"])):.3f}" data-track-index="3">'
        f'{_esc(ln["text"]).replace(chr(10), "<br/>")}</div>' for k, ln in enumerate(lines))
    loc_name = _esc(loc.get("name", ""))
    body = f"""<template>
<style>{SCENE_CSS}
#root{{background:{bottom}}}
</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
  <div id="{sid}-sky" class="pv-sky" style="height:{horizon * 100:.0f}%;background:{top}"></div>
  <div id="{sid}-ground" class="pv-ground" style="height:{(1 - horizon) * 100:.0f}%;background:{bottom}"></div>
  <div id="{sid}-cam" style="position:absolute;inset:0">{''.join(puppets)}</div>
  {f'<div id="{sid}-ost" class="pv-ost" style="color:{cols.get(chars[0], "#FF6B3D") if chars else "#FF6B3D"}">{_esc(ost_text)}</div>' if ost_text else ''}
  {caps}
  <div id="{sid}-mark" class="pv-mark" data-layout-ignore>{'' if all_approved else 'TECH TEST · PLACEHOLDER ART · NOT A FINAL VIDEO'}</div>
  <div id="{sid}-shot" class="pv-shot" data-layout-ignore>{_esc(sh["shot_id"])} · {loc_name} · {_esc(sh.get("shot_type", ""))}</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#{sid}-cam", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {dur}, ease: "sine.inOut", transformOrigin: "50% 80%" }}, 0);
{_acting_js(sid, chars, lines, dur, bool(ost_text))}
window.__timelines["{sid}"] = tl;
</script>
</template>
"""
    return body, all_approved


def _acting_js(sid: str, chars: list[str], lines: list[dict[str, Any]], dur: float, has_ost: bool) -> str:
    js = []
    for i, cid in enumerate(chars):
        sel = f"#{sid}-{cid}"
        # entrance with a little squash, then idle breathing; offsets differ per character
        js.append(f'tl.fromTo("{sel}", {{ y: 40, scaleY: 0.92 }}, {{ y: 0, scaleY: 1, duration: 0.35, ease: "back.out(2)" }}, {0.05 * i:.2f});')
        t = 0.5 + 0.13 * i
        while t + 0.8 < dur:
            js.append(f'tl.to("{sel}", {{ scaleY: 1.025, duration: 0.4, ease: "sine.inOut", yoyo: true, repeat: 1, transformOrigin: "50% 100%" }}, {t:.2f});')
            t += 1.6 + 0.2 * (i % 3)
        for ln in lines:
            if ln["speaker"] != cid:
                continue
            a, b = max(0.0, ln["start"]), min(dur - 0.05, ln["end"])
            k = a
            while k + 0.16 < b:  # mouth flaps while speaking
                js.append(f'tl.to("{sel}-mouth", {{ scaleY: 3.2, duration: 0.08, yoyo: true, repeat: 1 }}, {k:.2f});')
                k += 0.22
            js.append(f'tl.to("{sel}-head", {{ rotation: 4, duration: 0.25, yoyo: true, repeat: 1 }}, {a:.2f});')
    if has_ost:
        js.append(f'tl.fromTo("#{sid}-ost", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }}, 0.2);')
    return "\n".join(js)


def build_project(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any], root: Path, out_dir: Path,
                  audio: dict[str, Any] | None = None, fps: int = 24) -> dict[str, Any]:
    """Write the HyperFrames project. `audio` may hold paths: music, sfx, and a list of voice line entries."""
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "compositions").mkdir(parents=True)
    (out_dir / "assets" / "audio").mkdir(parents=True)
    hosts, approved = [], True
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            sid = "s" + sh["shot_id"].replace("-", "_")
            body, ok = scene_html(ep, sh, sc, bible, locations, root)
            approved &= ok
            (out_dir / "compositions" / f"{sid}.html").write_text(body, encoding="utf-8")
            dur = float(sh["end"]) - float(sh["start"])
            hosts.append(f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                         f'data-start="{float(sh["start"]):.3f}" data-duration="{dur:.3f}" data-track-index="1" '
                         f'data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
    for cid in {c for sc in ep["scenes"] for sh in sc["shots"] for c in sh.get("characters") or []}:
        art = approved_puppet(root, cid)
        if art:
            dest = out_dir / "assets" / "characters" / cid
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy2(art, dest / "puppet.svg")
    tags = []
    audio = audio or {}
    for key, vol, lane in (("music", 0.45, 5), ("sfx", 0.8, 6)):
        if audio.get(key):
            shutil.copy2(audio[key], out_dir / "assets" / "audio" / f"{key}.wav")
            tags.append(f'<audio id="pv-{key}" src="assets/audio/{key}.wav" data-start="0" data-volume="{vol}" '
                        f'data-track-index="{lane}"></audio>')
    for i, ln in enumerate(audio.get("voices") or []):
        name = Path(ln["file"]).name
        shutil.copy2(ln["file"], out_dir / "assets" / "audio" / name)
        tags.append(f'<audio id="pv-v{i + 1:02d}" src="assets/audio/{name}" data-start="{ln["at"]:.3f}" data-volume="1" '
                    f'data-track-index="7"></audio>')
    total = float(ep["duration_seconds"])
    index = f"""<!doctype html>
<html>
<head><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.3f}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
{chr(10).join(tags)}
</div>
<script>
window.__timelines["main"] = gsap.timeline({{ paused: true }});
</script>
</body>
</html>
"""
    (out_dir / "index.html").write_text(index, encoding="utf-8")
    meta = {"episode_id": ep["episode_id"], "duration": total, "fps": fps, "width": W, "height": H,
            "scenes": len(hosts), "approved_character_art": approved,
            "status": "episode_candidate" if approved else "tech_test_placeholder_art"}
    (out_dir / "pv-build.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta
