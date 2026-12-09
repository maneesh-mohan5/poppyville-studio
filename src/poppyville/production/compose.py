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
from ..animation import rig_motion as rm
from ..animation.puppets import inline as inline_puppet, load_rig
from ..animation.spec import normalize_animation_spec

W, H = 1080, 1920
COLOURS = {"oliver": "#1F7A7A", "emma": "#E8503A", "sophie": "#A98BE0", "leo": "#5BB8E8", "max": "#FFC83D",
           "charlie": "#C8963E", "daisy": "#2B2B2B"}
ANIMALS = {"charlie", "daisy"}
BACKDROPS = {  # (top colour, bottom colour, horizon fraction)
    "indoor": ("#FFF4E0", "#C9A27E", 0.66),
    "outdoor": ("#BFE6FA", "#7CC36F", 0.62),
    "mixed": ("#FFE9D6", "#E8C9A0", 0.64),
}


def approved_puppet(root: Path, cid: str) -> Path | None:
    p = root / "assets" / "characters" / cid / "puppet.svg"
    return p if p.is_file() else None


def puppet_art(root: Path, cid: str, use_candidates: bool = False) -> tuple[Path | None, bool]:
    """(art file, owner-approved?). Candidate art is only used when asked (tech tests) and never counts as approved."""
    art = approved_puppet(root, cid)
    if art is not None:
        return art, True
    cand = root / "assets" / "characters" / cid / "puppet-candidate.svg"
    return (cand, False) if use_candidates and cand.is_file() else (None, False)


def _esc(s: str) -> str:
    return html.escape(s, quote=True)


def _local_lines(ep: dict[str, Any], sh: dict[str, Any]) -> list[dict[str, Any]]:
    s0, s1 = float(sh["start"]), float(sh["end"])
    return [{"speaker": c["speaker"], "text": c["text"], "start": round(c["start"] - s0, 3), "end": round(c["end"] - s0, 3)}
            for c in build_captions(ep) if s0 <= c["start"] < s1]


def _puppet_html(cid: str, name: str, x: float, height_pct: int, idx: int, prefix: str, art: Path | None,
                 scale: float = 1.0) -> str:
    h = (300 + 520 * height_pct / 100 if cid not in ANIMALS else 200 + 160 * height_pct / 27) * scale
    w = h * (0.55 if cid not in ANIMALS else 1.3)
    col = COLOURS.get(cid, "#888")
    base = f"left:{x - w / 2:.0f}px;bottom:560px;width:{w:.0f}px;height:{h:.0f}px"
    if art is not None:   # rigged SVG, inlined so the animator can move its parts
        svg = inline_puppet(art.read_text(encoding="utf-8"), f"{prefix}-{cid}")
        return f'<div id="{prefix}-{cid}" class="pv-char pv-rigged" style="{base}">{svg}</div>'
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
.pv-prop{position:absolute;left:50%;top:48%;font-size:100px;filter:drop-shadow(0 10px 8px rgba(0,0,0,.15));transform:translate(-50%,-50%)}
.pv-eye{transform-origin:50% 50%}
.pv-mouth{transform-origin:50% 50%}
"""


def scene_html(ep: dict[str, Any], sh: dict[str, Any], sc: dict[str, Any], bible: dict[str, Any],
               locations: dict[str, Any], root: Path, use_candidates: bool = False) -> tuple[str, bool]:
    sid = "s" + sh["shot_id"].replace("-", "_")
    dur = round(float(sh["end"]) - float(sh["start"]), 3)
    loc = locations.get(sc.get("location") or ep["location"], {})
    top, bottom, horizon = BACKDROPS.get(loc.get("kind", "indoor"), BACKDROPS["indoor"])
    chars = list(sh.get("characters") or [])
    names = {k: c["name"] for k, c in bible["characters"].items()}
    heights = {k: c.get("relative_height_pct", 50) for k, c in bible["characters"].items()}
    all_approved = True
    puppets = []
    rigs: dict[str, dict[str, Any]] = {}
    scale = min(1.0, (3 / max(1, len(chars))) ** 0.6)
    left, right = 140, W - 140  # keep the cast inside the action-safe area
    for i, cid in enumerate(chars):
        x = left + (right - left) * (i + 1) / (len(chars) + 1)
        art, ok = puppet_art(root, cid, use_candidates)
        all_approved &= ok
        if art is not None:
            rigs[cid] = load_rig(root, cid) or {}
        puppets.append(_puppet_html(cid, names.get(cid, cid), x, heights.get(cid, 50), i, sid, art, scale))
    lines = _local_lines(ep, sh)
    ost = sh.get("on_screen_text")
    ost_text = "  ".join(str(x).split(" (")[0] for x in ost) if isinstance(ost, list) else (str(ost).split(" (")[0] if ost else "")
    animation = sh.get("animation") or {}
    prop_nodes = []
    prop_icons = {"apple":"🍎","apple_1":"🍎","apple_2":"🍎","apple_3":"🍎","apple_4":"🍎","apple_5":"🍎",
                  "ball":"⚽","book":"📘","cup":"🥤","plate":"🍽️","spoon":"🥄","toy":"🧸",
                  "watering_can":"🪴","flower":"🌼","leaf":"🍃","snack":"🍪","backpack":"🎒","soap_bubbles":"🫧"}
    for pi, event in enumerate(animation.get("actions", [])):
        prop = event.get("prop")
        if prop:
            prop_nodes.append(f'<div id="{sid}-prop-{pi}" class="pv-prop" data-layout-ignore>{prop_icons.get(prop, "⭐")}</div>')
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
  <div id="{sid}-cam" style="position:absolute;inset:0">{''.join(puppets)}{''.join(prop_nodes)}</div>
  {f'<div id="{sid}-ost" class="pv-ost" style="color:{COLOURS.get(chars[0], "#E8503A") if chars else "#E8503A"}">{_esc(ost_text)}</div>' if ost_text else ''}
  {caps}
  <div id="{sid}-mark" class="pv-mark" data-layout-ignore>{'' if all_approved else ('TECH TEST · CANDIDATE ART (NOT APPROVED) · NOT AN EPISODE' if rigs else 'TECH TEST · PLACEHOLDER ART · NOT AN EPISODE')}</div>
  <div id="{sid}-shot" class="pv-shot" data-layout-ignore>{_esc(sh["shot_id"])} · {loc_name} · {_esc(sh.get("shot_type", ""))}</div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo("#{sid}-cam", {{ scale: 1.0 }}, {{ scale: 1.06, duration: {dur}, ease: "sine.inOut", transformOrigin: "50% 80%" }}, 0);
{_acting_js(sid, chars, lines, dur, bool(ost_text), animation, rigs)}
window.__timelines["{sid}"] = tl;
</script>
</template>
"""
    return body, all_approved


def _acting_js(sid: str, chars: list[str], lines: list[dict[str, Any]], dur: float,
               has_ost: bool, animation: dict[str, Any] | None = None,
               rigs: dict[str, dict[str, Any]] | None = None) -> str:
    """Translate shot instructions into deterministic GSAP motion."""
    animation = animation or {}
    rigs = rigs or {}
    js: list[str] = []
    for i, cid in enumerate(chars):
        sel = f"#{sid}-{cid}"
        js.append(f'tl.fromTo("{sel}", {{ y: 40, scaleY: 0.92 }}, {{ y: 0, scaleY: 1, duration: 0.35, ease: "back.out(2)" }}, {0.05 * i:.2f});')
        if rigs.get(cid, {}).get("pivots"):      # rigged puppet: real blinks, breathing, tail and lip-flap
            p, rig = f"{sid}-{cid}", rigs[cid]
            js += rm.prepare(p) + rm.blinks(p, dur, seed=i) + rm.idle(p, rig, dur, seed=i)
            for ln in lines:
                if ln["speaker"] == cid:
                    js += rm.talk(p, max(0.0, ln["start"]), min(dur - 0.05, ln["end"]))
            continue
        t = 0.5 + 0.13 * i
        while t + 0.8 < dur:
            js.append(f'tl.to("{sel}", {{ scaleY: 1.025, duration: 0.4, ease: "sine.inOut", yoyo: true, repeat: 1, transformOrigin: "50% 100%" }}, {t:.2f});')
            t += 1.6 + 0.2 * (i % 3)
        for ln in lines:
            if ln["speaker"] == cid:
                a, b = max(0.0, ln["start"]), min(dur - 0.05, ln["end"])
                k = a
                while k + 0.16 < b:
                    js.append(f'tl.to("{sel}-mouth", {{ scaleY: 3.2, duration: 0.08, yoyo: true, repeat: 1 }}, {k:.2f});')
                    k += 0.22
                js.append(f'tl.to("{sel}-head", {{ rotation: 4, duration: 0.25, yoyo: true, repeat: 1 }}, {a:.2f});')

    motion = {
        "look_at": {"rotation": 5, "duration": .35, "yoyo": True, "repeat": 1},
        "head_tilt": {"rotation": 12, "duration": .3, "yoyo": True, "repeat": 1},
        "nod": {"rotation": 8, "duration": .18, "yoyo": True, "repeat": 3},
        "shake_head": {"rotation": 13, "duration": .12, "yoyo": True, "repeat": 5},
        "wave": {"rotation": -18, "duration": .18, "yoyo": True, "repeat": 5},
        "point": {"x": 26, "duration": .25, "yoyo": True, "repeat": 1},
        "walk_in": {"x": 70, "duration": .8, "ease": "power2.out"},
        "walk_out": {"x": -90, "duration": .8, "ease": "power2.in"},
        "run_in_place": {"y": -18, "duration": .16, "yoyo": True, "repeat": 5},
        "jump": {"y": -100, "duration": .28, "yoyo": True, "repeat": 1},
        "small_hop": {"y": -48, "duration": .2, "yoyo": True, "repeat": 1},
        "sit_down": {"y": 30, "scaleY": .88, "duration": .35},
        "stand_up": {"y": -30, "scaleY": 1, "duration": .35},
        "laugh": {"rotation": 4, "scale": 1.04, "duration": .16, "yoyo": True, "repeat": 5},
        "gasp": {"scale": 1.08, "duration": .2, "yoyo": True, "repeat": 1},
        "sneeze": {"rotation": -8, "scale": .94, "duration": .12, "yoyo": True, "repeat": 3},
        "sniff": {"x": 10, "duration": .18, "yoyo": True, "repeat": 2},
        "dance_bounce": {"y": -24, "rotation": 7, "duration": .22, "yoyo": True, "repeat": 5},
        "idle_breathe": {"scaleY": 1.025, "duration": .6, "yoyo": True, "repeat": 2}
    }
    expression_scale = {"happy": 1.2, "excited": 1.7, "surprised": 2.0, "worried": .7,
                        "sad": .7, "sleepy": .55, "laughing": 1.5, "guilty": .8,
                        "proud": 1.25, "confused": 1.1, "curious": 1.15, "disappointed": .75}
    for index, event in enumerate(animation.get("actions", [])):
        at = max(0.0, float(event.get("start", 0)))
        finish = min(dur, float(event.get("end", dur)))
        if finish <= at:
            continue
        cid, action, prop = event.get("character"), event.get("action"), event.get("prop")
        rig = rigs.get(cid, {}) if cid in chars else {}
        if rig.get("pivots"):
            if action:
                js += rm.action(f"{sid}-{cid}", rig, action, at, finish)
            if event.get("expression"):
                js += rm.expression(f"{sid}-{cid}", rig, event["expression"], at, finish)
        body_level = action in {"walk_in", "walk_out", "run_in_place", "jump", "small_hop", "sit_down", "stand_up", "dance_bounce"}
        if cid in chars and action in motion and (not rig.get("pivots") or body_level):
            props = dict(motion[action])
            props["duration"] = min(float(props.get("duration", .3)), finish - at)
            js.append(f'tl.to("#{sid}-{cid}", {json.dumps(props)}, {at:.3f});')
        if cid in chars and not rig.get("pivots") and event.get("expression") in expression_scale:
            scale = expression_scale[event["expression"]]
            js.append(f'tl.to("#{sid}-{cid}-head .pv-eye", {{scaleY:{scale:.2f}, duration:.12, yoyo:true, repeat:1}}, {at:.3f});')
        if prop:
            selector = f"#{sid}-prop-{index}"
            if action == "roll":
                js.append(f'tl.fromTo("{selector}", {{x:260, rotation:0, opacity:0}}, {{x:-260, rotation:360, opacity:1, duration:{finish-at:.3f}, ease:"none"}}, {at:.3f});')
            elif action == "bounce":
                js.append(f'tl.fromTo("{selector}", {{y:90}}, {{y:-90, duration:{min(.35,finish-at):.3f}, yoyo:true, repeat:3}}, {at:.3f});')
            elif action in {"pop_in", "slide_in"}:
                js.append(f'tl.fromTo("{selector}", {{scale:0, opacity:0}}, {{scale:1, opacity:1, duration:{min(.35,finish-at):.3f}, ease:"back.out(2)"}}, {at:.3f});')
            elif action == "pop_out":
                js.append(f'tl.to("{selector}", {{scale:0, opacity:0, duration:{min(.25,finish-at):.3f}}}, {at:.3f});')
            elif action == "fall_over":
                js.append(f'tl.to("{selector}", {{rotation:80, y:100, duration:{finish-at:.3f}}}, {at:.3f});')

    camera = (animation.get("camera") or {}).get("move", "static")
    camera_motion = {
        "push_in": {"scale": 1.12, "duration": dur, "transformOrigin": "50% 60%"},
        "pull_out": {"scale": .92, "duration": dur, "transformOrigin": "50% 60%"},
        "pan_left": {"x": -70, "duration": dur},
        "pan_right": {"x": 70, "duration": dur},
        "tilt_up": {"y": -55, "duration": dur},
        "tilt_down": {"y": 55, "duration": dur},
        "follow_action": {"x": 24, "duration": dur, "yoyo": True, "repeat": 1}
    }
    if camera in camera_motion:
        js.append(f'tl.to("#{sid}-cam", {json.dumps(camera_motion[camera])}, 0);')
    if has_ost:
        js.append(f'tl.fromTo("#{sid}-ost", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)" }}, 0.2);')
    return "\n".join(js)


def build_project(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any], root: Path, out_dir: Path,
                  audio: dict[str, Any] | None = None, fps: int = 24, use_candidates: bool = False) -> dict[str, Any]:
    """Write the HyperFrames project. audio may hold paths: music, sfx, and voice lines."""
    ep = normalize_animation_spec(ep)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "compositions").mkdir(parents=True)
    (out_dir / "assets" / "audio").mkdir(parents=True)
    hosts, approved = [], True
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            sid = "s" + sh["shot_id"].replace("-", "_")
            body, ok = scene_html(ep, sh, sc, bible, locations, root, use_candidates)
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
