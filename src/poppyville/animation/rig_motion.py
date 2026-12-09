"""GSAP motion for rigged puppets (WORKING): blinks, lip-flap, limb and tail moves, expressions.

All motion is written as deterministic GSAP calls on a timeline variable `tl`, positioned in seconds. Each function
takes the element-id prefix of one inlined puppet (`<prefix>-head`, `<prefix>-arm-r`, ...) and that puppet's rig
(pivot points in viewBox units), so parts turn around their joints via `svgOrigin`.
"""
from __future__ import annotations

import json
from typing import Any


def _o(rig: dict[str, Any], part: str) -> str:
    x, y = rig["pivots"].get(part, rig["pivots"].get("head", [0, 0]))
    return f"{x} {y}"


def _to(sel: str, props: dict[str, Any], at: float) -> str:
    return f'tl.to("#{sel}", {json.dumps(props)}, {at:.3f});'


def blinks(p: str, dur: float, seed: int = 0) -> list[str]:
    """A natural, deterministic blink every ~2.6-4 s."""
    js, t, k = [], 0.6 + (seed % 5) * 0.37, seed
    while t + 0.2 < dur:
        for side in ("l", "r"):
            js.append(_to(f"{p}-lid-{side}", {"scaleY": 1, "duration": 0.07, "yoyo": True, "repeat": 1,
                                               "transformOrigin": "50% 0%"}, t))
        k = (k * 7 + 3) % 11
        t += 2.6 + k * 0.13
    return js


def talk(p: str, start: float, end: float) -> list[str]:
    """Lip-flap: the open mouth opens and closes about 4.5 times a second while the line plays."""
    js, t, k = [], start, 0
    while t + 0.12 < end:
        amount = (0.65, 1.0, 0.8, 0.95, 0.55)[k % 5]
        js.append(_to(f"{p}-mouth-open", {"scaleY": amount, "duration": 0.09, "yoyo": True, "repeat": 1,
                                           "transformOrigin": "50% 0%"}, t))
        t += 0.22
        k += 1
    js.append(_to(f"{p}-head", {"rotation": 3, "duration": 0.25, "yoyo": True, "repeat": 1}, start))
    return js


def idle(p: str, rig: dict[str, Any], dur: float, seed: int = 0) -> list[str]:
    """Breathing for everyone; animals also wag their tail."""
    js = [f'tl.to("#{p}-torso", {{scaleY: 1.025, duration: 1.1, yoyo: true, repeat: {max(1, int(dur / 1.1))}, '
          f'ease: "sine.inOut", svgOrigin: "{_o(rig, "head")}"}}, {0.2 + seed * 0.13:.2f});']
    if "tail" in rig["pivots"]:
        js.append(f'tl.to("#{p}-tail", {{rotation: 14, duration: 0.32, yoyo: true, repeat: {max(1, int(dur / 0.32))}, '
                  f'ease: "sine.inOut", svgOrigin: "{_o(rig, "tail")}"}}, 0.1);')
    return js


# action -> list of (part, props) applied to the rig; durations are clipped to the action window by the caller
RIG_ACTIONS: dict[str, list[tuple[str, dict[str, Any]]]] = {
    "wave": [("arm-r", {"rotation": -140, "duration": 0.3}), ("arm-r", {"rotation": -118, "duration": 0.18, "yoyo": True, "repeat": 5})],
    "point": [("arm-r", {"rotation": -80, "duration": 0.25})],
    "nod": [("head", {"rotation": 6, "y": 6, "duration": 0.16, "yoyo": True, "repeat": 3})],
    "shake_head": [("head", {"rotation": 9, "duration": 0.11, "yoyo": True, "repeat": 5})],
    "head_tilt": [("head", {"rotation": 11, "duration": 0.3, "yoyo": True, "repeat": 1})],
    "look_at": [("head", {"rotation": -6, "duration": 0.3, "yoyo": True, "repeat": 1})],
    "laugh": [("head", {"rotation": -7, "duration": 0.14, "yoyo": True, "repeat": 5}),
              ("mouth-open", {"scaleY": 1, "duration": 0.14, "yoyo": True, "repeat": 5})],
    "gasp": [("mouth-open", {"scaleY": 1, "duration": 0.15}), ("brow-l", {"y": -10, "duration": 0.15}),
             ("brow-r", {"y": -10, "duration": 0.15})],
    "sneeze": [("head", {"rotation": 14, "duration": 0.12, "yoyo": True, "repeat": 1})],
    "sniff": [("head", {"x": 8, "duration": 0.15, "yoyo": True, "repeat": 3})],
}
WALK = {"human": ("leg-l", "leg-r", 22), "dog": ("leg-fl", "leg-bl", 26), "cat": ("leg-fl", "leg-bl", 24)}

EXPRESSIONS: dict[str, list[tuple[str, dict[str, Any]]]] = {
    "happy": [("brow-l", {"y": -4}), ("brow-r", {"y": -4})],
    "excited": [("brow-l", {"y": -10}), ("brow-r", {"y": -10}), ("mouth-open", {"scaleY": 0.7})],
    "surprised": [("brow-l", {"y": -14}), ("brow-r", {"y": -14}), ("mouth-open", {"scaleY": 0.9})],
    "curious": [("brow-l", {"y": -10}), ("head", {"rotation": 6})],
    "confused": [("brow-l", {"y": -10}), ("brow-r", {"y": 4}), ("head", {"rotation": -7})],
    "worried": [("brow-l", {"rotation": -12, "y": -4}), ("brow-r", {"rotation": 12, "y": -4})],
    "sad": [("brow-l", {"rotation": -14}), ("brow-r", {"rotation": 14}), ("head", {"rotation": -4, "y": 6})],
    "sleepy": [("lid-l", {"scaleY": 0.55}), ("lid-r", {"scaleY": 0.55})],
    "guilty": [("brow-l", {"rotation": -10}), ("brow-r", {"rotation": 10}), ("head", {"rotation": 5, "y": 5})],
    "proud": [("head", {"rotation": -5, "y": -6}), ("brow-l", {"y": -5}), ("brow-r", {"y": -5})],
    "disappointed": [("brow-l", {"rotation": -9}), ("brow-r", {"rotation": 9}), ("head", {"y": 6})],
    "laughing": [("mouth-open", {"scaleY": 1}), ("brow-l", {"y": -6}), ("brow-r", {"y": -6})],
}


def action(p: str, rig: dict[str, Any], name: str, start: float, end: float) -> list[str]:
    """Rig-level motion for one catalogue action; whole-body moves stay with the renderer."""
    js: list[str] = []
    span = max(0.1, end - start)
    if name in ("walk_in", "walk_out", "run_in_place", "dance_bounce"):
        a, b, deg = WALK.get(rig["kind"], WALK["human"])
        step = 0.16 if name == "run_in_place" else 0.24
        reps = max(1, int(span / step) - 1)
        for part, sign in ((a, 1), (b, -1)):
            js.append(f'tl.fromTo("#{p}-{part}", {{rotation: {-sign * deg}}}, {{rotation: {sign * deg}, duration: {step}, '
                      f'yoyo: true, repeat: {reps}, ease: "sine.inOut", svgOrigin: "{_o(rig, part)}"}}, {start:.3f});')
        if rig["kind"] == "human":
            for part, sign in (("arm-l", -1), ("arm-r", 1)):
                js.append(f'tl.fromTo("#{p}-{part}", {{rotation: {-sign * 14}}}, {{rotation: {sign * 14}, duration: {step}, '
                          f'yoyo: true, repeat: {reps}, ease: "sine.inOut", svgOrigin: "{_o(rig, part)}"}}, {start:.3f});')
        return js
    t = start
    for part, props in RIG_ACTIONS.get(name, []):
        if part not in rig["pivots"] and part not in ("mouth-open", "brow-l", "brow-r"):
            continue
        pr = dict(props)
        pr["duration"] = min(float(pr.get("duration", 0.3)), span)
        if part in rig["pivots"]:
            pr["svgOrigin"] = _o(rig, part)
        else:
            pr["transformOrigin"] = "50% 0%" if part == "mouth-open" else "50% 50%"
        js.append(_to(f"{p}-{part}", pr, t))
        if part.startswith("arm") and not pr.get("yoyo"):
            t += pr["duration"]
    if name in ("wave", "point", "gasp"):   # settle back afterwards
        back = max(start, end - 0.25)
        for part in ("arm-r", "mouth-open", "brow-l", "brow-r"):
            props = {"rotation": 0, "y": 0, "duration": 0.22} if part != "mouth-open" else {"scaleY": 0.01, "duration": 0.18}
            if part in rig["pivots"]:
                props["svgOrigin"] = _o(rig, part)
            js.append(_to(f"{p}-{part}", props, back))
    return js


def expression(p: str, rig: dict[str, Any], name: str, start: float, end: float) -> list[str]:
    """Hold an expression for the window, then relax."""
    js = []
    for part, props in EXPRESSIONS.get(name, []):
        on = dict(props, duration=0.18)
        off = {k: (0.01 if k == "scaleY" and part in ("mouth-open", "lid-l", "lid-r") else 0) for k in props}
        off["duration"] = 0.2
        if part in rig["pivots"]:
            on["svgOrigin"] = off["svgOrigin"] = _o(rig, part)
        else:
            on["transformOrigin"] = off["transformOrigin"] = "50% 0%" if part.startswith(("mouth", "lid")) else "50% 50%"
        js.append(_to(f"{p}-{part}", on, start))
        js.append(_to(f"{p}-{part}", off, max(start + 0.2, end - 0.2)))
    return js


def prepare(p: str) -> list[str]:
    """Hidden-by-default parts (eyelids, open mouth) become animatable: collapsed to their top edge, then shown."""
    return [f'tl.set("#{p}-{part}", {{scaleY: 0.01, opacity: 1, transformOrigin: "50% 0%"}}, 0);'
            for part in ("lid-l", "lid-r", "mouth-open")]
