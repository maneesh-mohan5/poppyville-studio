"""Rigged character puppets in the soft 3D cartoon style (owner choice, 9 Dec 2026).

WORKING generator, CANDIDATE art. Every character is drawn from the character bible as a layered SVG whose parts
(head, eyes, eyelids, brows, mouth, arms, legs, ears, tail) are separate groups, so the renderer can move them:
blinking, lip-flap, waving, walking, tail wags and expressions. Soft 3D look = radial-gradient shading with a top-left
key light, rim highlights, blush and a soft contact shadow; no textures, no network, fully deterministic.

Files (per character, under assets/characters/<id>/):
- puppet-candidate.svg  generated here; usable in tech tests only.
- rig.json              part ids and pivot points (viewBox units) for the animator.
- puppet.svg            exists only after the OWNER approves the candidate (`approve_puppet`). Its presence is what
                        lets a production run call its output an episode candidate, so this module never writes it
                        on its own.

Every id in the SVG starts with the token PFX; the renderer replaces it so several puppets can share one page.
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

PFX = "PFX"
HUMAN_VB = (600, 1000)
ANIMAL_VB = (800, 600)
INK = "#3A2A22"


# ---------- colour helpers ----------

def _rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _hex(r: float, g: float, b: float) -> str:
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def shade(h: str, amt: float) -> str:
    """amt > 0 lightens towards white, amt < 0 darkens towards black."""
    r, g, b = _rgb(h)
    if amt >= 0:
        return _hex(r + (255 - r) * amt, g + (255 - g) * amt, b + (255 - b) * amt)
    return _hex(r * (1 + amt), g * (1 + amt), b * (1 + amt))


class _Defs:
    """Collects one soft-3D radial gradient per colour."""

    def __init__(self) -> None:
        self.items: dict[str, str] = {}

    def soft(self, colour: str, light: float = 0.32, dark: float = -0.22) -> str:
        gid = f"{PFX}-g{colour.lstrip('#').lower()}"
        if gid not in self.items:
            self.items[gid] = (
                f'<radialGradient id="{gid}" cx="0.36" cy="0.30" r="0.85" fx="0.32" fy="0.24">'
                f'<stop offset="0" stop-color="{shade(colour, light)}"/>'
                f'<stop offset="0.55" stop-color="{colour}"/>'
                f'<stop offset="1" stop-color="{shade(colour, dark)}"/></radialGradient>')
        return f"url(#{gid})"

    def svg(self) -> str:
        return ("<defs>" + "".join(self.items.values()) +
                f'<radialGradient id="{PFX}-shadow"><stop offset="0" stop-color="#000" stop-opacity="0.28"/>'
                f'<stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>'
                f'<filter id="{PFX}-soft" x="-10%" y="-10%" width="120%" height="120%">'
                f'<feGaussianBlur stdDeviation="1.2"/></filter></defs>')


# ---------- character specs (from bible/character-bible.json, kept explicit so art changes are reviewable) ----------

SKIN = {"medium": "#B9784E", "light": "#D29A6E"}
HAIR = "#1E1A1D"

HUMANS: dict[str, dict[str, Any]] = {
    "oliver": {"heads": 4.5, "skin": SKIN["medium"], "shirt": "#1F7A7A", "bottom": ("trousers", "#C8B48A"),
               "shoes": "#7A5232", "width": 1.18, "hair": "short_wavy", "beard": True, "eye": 0.17, "brow": 9},
    "emma": {"heads": 4.3, "skin": SKIN["light"], "shirt": "#E8503A", "bottom": ("trousers", "#4F78B0"),
             "shoes": "#F4F1EA", "width": 0.98, "waist": 0.78, "hair": "ponytail", "earrings": True, "lashes": True, "eye": 0.18,
             "brow": 6, "trim": "#FFF4E0"},
    "sophie": {"heads": 3.3, "skin": SKIN["light"], "shirt": "#A98BE0", "bottom": ("shorts", "#2E3B66"),
               "shoes": "#FFFFFF", "laces": "#7B4FC9", "width": 0.86, "hair": "pigtails", "star": True,
               "lashes": True, "eye": 0.21, "brow": 6},
    "leo": {"heads": 3.0, "skin": SKIN["medium"], "shirt": "#5BB8E8", "bottom": ("shorts", "#8C9096"),
            "shoes": "#D93A2F", "width": 0.92, "hair": "messy_cowlick", "gap_tooth": True, "eye": 0.22, "brow": 7,
            "lean": 4},
    "max": {"heads": 2.5, "skin": SKIN["light"], "shirt": "#FFFFFF", "bottom": ("dungarees", "#FFC83D"),
            "shoes": "#FFFFFF", "width": 0.98, "hair": "single_curl", "eye": 0.25, "brow": 5, "blush": 0.55},
}


# ---------- humans ----------

def _human(cid: str, s: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    W, H = HUMAN_VB
    d = _Defs()
    cx = W / 2
    head_d = H / s["heads"] * (1.06 if s["heads"] < 3.5 else 1.0)
    r = head_d / 2
    hy = r + 6                                  # head centre
    neck = head_d * 0.97
    feet = H - 8
    shoe_h = max(26, head_d * 0.11)
    adult = s["heads"] >= 3.5
    hip = neck + (feet - neck) * (0.53 if adult else 0.42)
    tw = head_d * 1.16 * s["width"] if adult else head_d * 0.78 * s["width"]
    arm_t = tw * (0.19 if adult else 0.26)
    leg_t = tw * (0.22 if adult else 0.30)
    sh_y = neck + arm_t * 0.55
    arm_len = (hip - neck) * (0.98 if adult else 1.02)
    skin, shirt = s["skin"], s["shirt"]
    kind, bcol = s["bottom"]
    pivots: dict[str, list[float]] = {}
    out: list[str] = []

    out.append(f'<ellipse cx="{cx}" cy="{feet - 2}" rx="{tw * 0.95:.0f}" ry="{shoe_h * 0.6:.0f}" fill="url(#{PFX}-shadow)"/>')


    # legs
    leg_top = hip - leg_t * 0.3
    for side, sx in (("l", -1), ("r", 1)):
        lx = cx + sx * tw * 0.21
        pivots[f"leg-{side}"] = [round(lx, 1), round(leg_top, 1)]
        leg_len = feet - shoe_h * 0.6 - leg_top
        g = [f'<g id="{PFX}-leg-{side}">']
        g.append(f'<rect x="{lx - leg_t / 2:.1f}" y="{leg_top:.1f}" width="{leg_t:.1f}" height="{leg_len:.1f}" '
                 f'rx="{leg_t / 2:.1f}" fill="{d.soft(skin)}"/>')
        cover = {"trousers": 1.0, "dungarees": 0.55, "shorts": 0.42}[kind]
        g.append(f'<rect x="{lx - leg_t * 0.56:.1f}" y="{leg_top:.1f}" width="{leg_t * 1.12:.1f}" '
                 f'height="{leg_len * cover:.1f}" rx="{leg_t * 0.45:.1f}" fill="{d.soft(bcol)}"/>')
        sxc = lx + sx * leg_t * 0.15
        g.append(f'<path d="M{sxc - leg_t * 0.8:.1f},{feet - 4:.1f} Q{sxc - leg_t * 0.85:.1f},{feet - shoe_h * 1.15:.1f} {sxc:.1f},{feet - shoe_h * 1.15:.1f} '
                 f'Q{sxc + leg_t * 0.9:.1f},{feet - shoe_h * 1.1:.1f} {sxc + leg_t * 0.85:.1f},{feet - 4:.1f} Z" fill="{d.soft(s["shoes"], 0.25, -0.3)}"/>'
                 f'<rect x="{sxc - leg_t * 0.85:.1f}" y="{feet - 9:.1f}" width="{leg_t * 1.7:.1f}" height="9" rx="4.5" fill="#EFE9DD"/>')
        if s.get("laces"):
            g.append(f'<path d="M{lx - leg_t * 0.3:.1f},{feet - shoe_h * 0.7:.1f} h{leg_t * 0.6:.1f}" '
                     f'stroke="{s["laces"]}" stroke-width="5" stroke-linecap="round"/>')
        g.append("</g>")
        out.append("".join(g))

    # torso
    body = [f'<g id="{PFX}-torso">']
    nk_w = r * (0.34 if adult else 0.3)
    body.append(f'<rect x="{cx - nk_w / 2:.1f}" y="{hy + r * 0.6:.1f}" width="{nk_w:.1f}" height="{neck - hy - r * 0.5:.1f}" '
                f'rx="{nk_w * 0.4:.1f}" fill="{shade(skin, -0.16)}"/>')
    waist = tw * s.get("waist", 0.9) / 2
    top_y, bot_y, sw = neck - 2, hip + leg_t * 0.5, tw / 2
    body.append(f'<path d="M{cx - sw:.1f},{top_y + tw * 0.28:.1f} Q{cx - sw:.1f},{top_y:.1f} {cx - sw * 0.55:.1f},{top_y:.1f} '
                f'L{cx + sw * 0.55:.1f},{top_y:.1f} Q{cx + sw:.1f},{top_y:.1f} {cx + sw:.1f},{top_y + tw * 0.28:.1f} '
                f'L{cx + waist:.1f},{bot_y - tw * 0.12:.1f} Q{cx + waist:.1f},{bot_y:.1f} {cx + waist * 0.7:.1f},{bot_y:.1f} '
                f'L{cx - waist * 0.7:.1f},{bot_y:.1f} Q{cx - waist:.1f},{bot_y:.1f} {cx - waist:.1f},{bot_y - tw * 0.12:.1f} Z" '
                f'fill="{d.soft(shirt)}"/>')
    body.append(f'<ellipse cx="{cx:.1f}" cy="{top_y + 4:.1f}" rx="{nk_w * 0.9:.1f}" ry="{tw * 0.05:.1f}" fill="#000" opacity="0.12"/>')
    if kind == "dungarees":
        by = neck + (hip - neck) * 0.38
        body.append(f'<rect x="{cx - tw * 0.5:.1f}" y="{by:.1f}" width="{tw:.1f}" height="{hip - by + leg_t * 0.55:.1f}" '
                    f'rx="{tw * 0.3:.1f}" fill="{d.soft(bcol)}"/>')
        body.append(f'<rect x="{cx - tw * 0.24:.1f}" y="{by - tw * 0.18:.1f}" width="{tw * 0.48:.1f}" height="{tw * 0.36:.1f}" '
                    f'rx="10" fill="{d.soft(bcol)}"/>')
        for sx in (-1, 1):
            body.append(f'<path d="M{cx + sx * tw * 0.2:.1f},{by - tw * 0.12:.1f} L{cx + sx * tw * 0.36:.1f},{neck + 6:.1f}" '
                        f'stroke="{shade(bcol, -0.12)}" stroke-width="{tw * 0.09:.1f}" stroke-linecap="round"/>')
            body.append(f'<circle cx="{cx + sx * tw * 0.2:.1f}" cy="{by - tw * 0.1:.1f}" r="{tw * 0.04:.1f}" fill="#FFF7D6"/>')
    else:
        body.append(f'<rect x="{cx - tw * 0.5:.1f}" y="{hip - leg_t * 0.2:.1f}" width="{tw:.1f}" height="{leg_t * 0.75:.1f}" '
                    f'rx="{leg_t * 0.3:.1f}" fill="{d.soft(bcol)}"/>')
    if cid == "oliver":   # henley placket with three buttons
        body.append(f'<path d="M{cx:.0f},{neck + 4:.0f} v{tw * 0.3:.0f}" stroke="{shade(shirt, -0.25)}" stroke-width="5"/>')
        for k in range(3):
            body.append(f'<circle cx="{cx + 7:.0f}" cy="{neck + 14 + k * tw * 0.09:.0f}" r="4.5" fill="#F3EBD9"/>')
    if s.get("trim"):     # Emma's embroidered neckline
        body.append(f'<path d="M{cx - tw * 0.16:.0f},{neck + 2:.0f} Q{cx:.0f},{neck + tw * 0.2:.0f} {cx + tw * 0.16:.0f},{neck + 2:.0f}" '
                    f'fill="none" stroke="{s["trim"]}" stroke-width="6" stroke-dasharray="2 7" stroke-linecap="round"/>')
    if s.get("star"):
        sy, sr = neck + (hip - neck) * 0.38, tw * 0.1
        pts = " ".join(f"{cx + sr * (1 if k % 2 == 0 else 0.45) * math.sin(k * 0.6283):.1f},"
                       f"{sy - sr * (1 if k % 2 == 0 else 0.45) * math.cos(k * 0.6283):.1f}" for k in range(10))
        body.append(f'<polygon points="{pts}" fill="#FFFFFF"/>')
    body.append(f'<path d="M{cx - tw * 0.36:.0f},{neck + 10:.0f} Q{cx - tw * 0.42:.0f},{(neck + hip) / 2:.0f} {cx - tw * 0.34:.0f},{hip:.0f}" '
                f'fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="8" stroke-linecap="round"/>')
    body.append("</g>")
    out.append("".join(body))

    # arms (sleeve over skin, hand at the end); rotate around the shoulder
    for side, sx in (("l", -1), ("r", 1)):
        ax = cx + sx * (tw / 2 - arm_t * 0.35)
        pivots[f"arm-{side}"] = [round(ax, 1), round(sh_y, 1)]
        sleeve = arm_len * (0.95 if cid == "max" else 0.42)
        g = [f'<g id="{PFX}-arm-{side}">']
        g.append(f'<rect x="{ax - arm_t / 2:.1f}" y="{sh_y - arm_t / 2:.1f}" width="{arm_t:.1f}" height="{arm_len:.1f}" '
                 f'rx="{arm_t / 2:.1f}" fill="{d.soft(skin)}" transform="rotate({-sx * 9} {ax:.1f} {sh_y:.1f})"/>')
        g.append(f'<rect x="{ax - arm_t * 0.58:.1f}" y="{sh_y - arm_t * 0.6:.1f}" width="{arm_t * 1.16:.1f}" height="{sleeve:.1f}" '
                 f'rx="{arm_t * 0.55:.1f}" fill="{d.soft(shirt)}" transform="rotate({-sx * 9} {ax:.1f} {sh_y:.1f})"/>')
        hx = ax + sx * arm_len * 0.156
        hyy = sh_y + arm_len * 0.97
        hr = arm_t * (0.62 if adult else 0.56)
        g.append(f'<ellipse cx="{hx:.1f}" cy="{hyy + hr * 0.15:.1f}" rx="{hr * 0.85:.1f}" ry="{hr * 1.05:.1f}" fill="{d.soft(skin)}"/>'
                 f'<ellipse cx="{hx - sx * hr * 0.7:.1f}" cy="{hyy - hr * 0.1:.1f}" rx="{hr * 0.3:.1f}" ry="{hr * 0.5:.1f}" '
                 f'fill="{d.soft(skin)}" transform="rotate({sx * 25} {hx - sx * hr * 0.7:.1f} {hyy - hr * 0.1:.1f})"/>')
        g.append("</g>")
        out.append("".join(g))

    # head (rotates around the neck)
    pivots["head"] = [cx, round(neck, 1)]
    head = [f'<g id="{PFX}-head">']
    for sx in (-1, 1):                                      # ears
        head.append(f'<ellipse cx="{cx + sx * r * 0.87:.1f}" cy="{hy + r * 0.12:.1f}" rx="{r * 0.11:.1f}" ry="{r * 0.16:.1f}" '
                    f'fill="{d.soft(skin)}"/>'
                    f'<ellipse cx="{cx + sx * r * 0.88:.1f}" cy="{hy + r * 0.13:.1f}" rx="{r * 0.05:.1f}" ry="{r * 0.08:.1f}" '
                    f'fill="{shade(skin, -0.15)}"/>')
    if s.get("earrings"):
        for sx in (-1, 1):
            head.append(f'<circle cx="{cx + sx * r * 0.95:.1f}" cy="{hy + r * 0.3:.1f}" r="{r * 0.05:.1f}" fill="#E7B53C"/>')
    jaw = 0.95 if cid == "oliver" else 1.0
    head.append(f'<ellipse cx="{cx}" cy="{hy:.1f}" rx="{r * 0.9 * jaw:.1f}" ry="{r * 0.95:.1f}" fill="{d.soft(skin, 0.28, -0.18)}"/>')
    head.append(_hair_front(s["hair"], cx, hy, r, d))
    if s.get("beard"):
        head.append(f'<path d="M{cx - r * 0.84:.1f},{hy + r * 0.12:.1f} Q{cx - r * 0.8:.1f},{hy + r * 0.9:.1f} {cx:.1f},{hy + r * 1.0:.1f} '
                    f'Q{cx + r * 0.8:.1f},{hy + r * 0.9:.1f} {cx + r * 0.84:.1f},{hy + r * 0.12:.1f} '
                    f'Q{cx + r * 0.72:.1f},{hy + r * 0.5:.1f} {cx + r * 0.42:.1f},{hy + r * 0.66:.1f} '
                    f'Q{cx:.1f},{hy + r * 0.78:.1f} {cx - r * 0.42:.1f},{hy + r * 0.66:.1f} '
                    f'Q{cx - r * 0.72:.1f},{hy + r * 0.5:.1f} {cx - r * 0.84:.1f},{hy + r * 0.12:.1f} Z" fill="{d.soft(HAIR, 0.22)}"/>'
                    f'<path d="M{cx - r * 0.3:.1f},{hy + r * 0.47:.1f} Q{cx:.1f},{hy + r * 0.36:.1f} {cx + r * 0.3:.1f},{hy + r * 0.47:.1f}" '
                    f'fill="none" stroke="{HAIR}" stroke-width="{r * 0.09:.1f}" stroke-linecap="round"/>')
    head.append(_face(cx, hy, r, skin, s, d))
    head.append("</g>")
    out.append("".join(head))

    rig = {"kind": "human", "viewBox": [W, H], "pivots": pivots,
           "parts": ["head", "torso", "arm-l", "arm-r", "leg-l", "leg-r", "mouth", "mouth-open", "lid-l", "lid-r",
                     "brow-l", "brow-r"]}
    return _wrap(d, out, W, H, cid), rig


def _hair_front(style: str, cx: float, hy: float, r: float, d: _Defs) -> str:
    """Hair as a cap that wraps the whole top of the skull, a style-specific hairline, and a soft shine."""
    hair = d.soft(HAIR, 0.24, -0.1)

    def P(x: float, y: float) -> str:          # point relative to the head centre, in head radii
        return f"{cx + r * x:.1f},{hy + r * y:.1f}"

    def cap(hairline: str, side_y: float = 0.05, width: float = 0.95) -> str:
        return (f'<path d="M{P(-width, side_y)} A{r * width:.1f} {r * 1.04:.1f} 0 0 1 {P(width, side_y)} {hairline} Z" '
                f'fill="{hair}"/>')

    def shine(y: float = -0.72) -> str:
        return (f'<path d="M{P(-0.5, y + 0.12)} Q{P(-0.1, y - 0.12)} {P(0.35, y + 0.02)}" fill="none" stroke="#FFFFFF" '
                f'stroke-opacity="0.28" stroke-width="{r * 0.07:.1f}" stroke-linecap="round"/>')

    if style == "short_wavy":                   # Oliver: short, wavy, a little tousled on top
        line = (f"C{P(0.86, -0.3)} {P(0.6, -0.5)} {P(0.35, -0.46)} C{P(0.15, -0.58)} {P(-0.1, -0.48)} {P(-0.3, -0.55)} "
                f"C{P(-0.55, -0.45)} {P(-0.82, -0.35)} {P(-0.95, 0.05)}")
        return cap(line, 0.05, 0.95) + shine()
    if style == "ponytail":                     # Emma: side-swept front, ponytail and mustard scrunchie at one side
        line = f"C{P(0.9, -0.4)} {P(0.5, -0.66)} {P(0.05, -0.62)} C{P(-0.45, -0.5)} {P(-0.8, -0.2)} {P(-0.95, 0.25)}"
        tail = (f'<path d="M{P(-0.9, 0.35)} C{P(-1.25, 0.6)} {P(-1.2, 1.3)} {P(-0.85, 1.55)} C{P(-0.95, 1.1)} {P(-0.8, 0.75)} {P(-0.7, 0.5)} Z" '
                f'fill="{hair}"/>'
                f'<ellipse cx="{cx - r * 0.9:.1f}" cy="{hy + r * 0.45:.1f}" rx="{r * 0.15:.1f}" ry="{r * 0.11:.1f}" fill="{d.soft("#E5A92E")}"/>')
        return tail + cap(line, 0.25, 0.97) + shine(-0.75)
    if style == "pigtails":                     # Sophie: straight fringe, two low braided pigtails with lavender ribbons
        line = f"L{P(0.9, -0.22)} L{P(0.7, -0.36)} L{P(-0.7, -0.36)} L{P(-0.9, -0.22)}"
        out = [cap(line, 0.1, 0.95)]
        for sx in (-1, 1):
            bx = 0.98 * sx
            for k in range(4):
                out.append(f'<ellipse cx="{cx + r * (bx + sx * 0.06):.1f}" cy="{hy + r * (0.42 + k * 0.19):.1f}" '
                           f'rx="{r * (0.14 - k * 0.015):.1f}" ry="{r * 0.11:.1f}" fill="{hair}"/>')
            rx_ = cx + r * (bx + sx * 0.02)
            out.append(f'<path d="M{rx_:.1f},{hy + r * 0.3:.1f} l{sx * r * 0.18:.1f},{-r * 0.14:.1f} l{0:.1f},{r * 0.28:.1f} Z '
                       f'M{rx_:.1f},{hy + r * 0.3:.1f} l{-sx * r * 0.18:.1f},{-r * 0.14:.1f} l{0:.1f},{r * 0.28:.1f} Z" '
                       f'fill="{d.soft("#A98BE0")}"/>')
        return "".join(out) + shine()
    if style == "messy_cowlick":                # Leo: short messy hair with a cowlick tuft at the front
        spikes = " ".join(f"L{P(x, y)}" for x, y in ((0.8, -0.32), (0.62, -0.5), (0.48, -0.38), (0.3, -0.56), (0.12, -0.42),
                                                     (-0.08, -0.6), (-0.26, -0.44), (-0.44, -0.58), (-0.6, -0.4), (-0.82, -0.3)))
        lick = (f'<path d="M{P(0.02, -1.0)} q{r * 0.04:.1f},-{r * 0.34:.1f} {r * 0.3:.1f},-{r * 0.26:.1f}" fill="none" '
                f'stroke="{HAIR}" stroke-width="{r * 0.1:.1f}" stroke-linecap="round"/>')
        return cap(spikes + f" L{P(-0.95, 0.02)}", 0.02, 0.95) + lick + shine()
    if style == "single_curl":                  # Max: nearly bald with one soft curl on top
        return (f'<path d="M{P(-0.05, -0.92)} c-{r * 0.02:.1f},-{r * 0.26:.1f} {r * 0.3:.1f},-{r * 0.3:.1f} '
                f'{r * 0.26:.1f},-{r * 0.08:.1f} c-{r * 0.02:.1f},{r * 0.1:.1f} -{r * 0.14:.1f},{r * 0.1:.1f} -{r * 0.12:.1f},0" '
                f'fill="none" stroke="{HAIR}" stroke-width="{r * 0.07:.1f}" stroke-linecap="round"/>')
    return ""


def _face(cx: float, hy: float, r: float, skin: str, s: dict[str, Any], d: _Defs) -> str:
    e = s["eye"]
    ey, ex = hy + r * 0.08, r * 0.36
    rx, ry = r * e, r * e * 1.12
    out = []
    blush = s.get("blush", 0.35)
    for sx in (-1, 1):
        out.append(f'<ellipse cx="{cx + sx * r * 0.55:.1f}" cy="{hy + r * 0.42:.1f}" rx="{r * 0.16:.1f}" ry="{r * 0.1:.1f}" '
                   f'fill="#F07C7C" opacity="{blush}"/>')
    out.append(f'<g id="{PFX}-eyes">')
    for side, sx in (("l", -1), ("r", 1)):
        x = cx + sx * ex
        out.append(f'<g class="pv-eye" id="{PFX}-eye-{side}">'
                   f'<ellipse cx="{x:.1f}" cy="{ey:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#FFFFFF"/>'
                   f'<circle cx="{x + rx * 0.08:.1f}" cy="{ey + ry * 0.12:.1f}" r="{rx * 0.72:.1f}" fill="{d.soft("#4A2A16", 0.25, -0.35)}"/>'
                   f'<circle cx="{x + rx * 0.1:.1f}" cy="{ey + ry * 0.14:.1f}" r="{rx * 0.4:.1f}" fill="#120A06"/>'
                   f'<circle cx="{x - rx * 0.18:.1f}" cy="{ey - ry * 0.18:.1f}" r="{rx * 0.24:.1f}" fill="#FFFFFF"/>'
                   f'<circle cx="{x + rx * 0.32:.1f}" cy="{ey + ry * 0.36:.1f}" r="{rx * 0.1:.1f}" fill="#FFFFFF" opacity="0.8"/></g>')
        out.append(f'<path d="M{x - rx * 1.0:.1f},{ey - ry * 0.15:.1f} Q{x:.1f},{ey - ry * 1.32:.1f} {x + rx * 1.0:.1f},{ey - ry * 0.15:.1f}" '
                   f'fill="none" stroke="{INK}" stroke-width="{r * 0.025:.1f}" stroke-linecap="round" opacity="0.75"/>')
        if s.get("lashes"):
            out.append(f'<path d="M{x + sx * rx * 0.75:.1f},{ey - ry * 0.65:.1f} l{sx * rx * 0.32:.1f},-{ry * 0.22:.1f}" '
                       f'stroke="{INK}" stroke-width="{r * 0.03:.1f}" stroke-linecap="round"/>')
    out.append("</g>")
    for side, sx in (("l", -1), ("r", 1)):    # eyelids: scaleY 0 = open, 1 = closed (pivot at the top of the eye)
        x = cx + sx * ex
        out.append(f'<rect id="{PFX}-lid-{side}" x="{x - rx * 1.12:.1f}" y="{ey - ry * 1.12:.1f}" width="{rx * 2.24:.1f}" '
                   f'height="{ry * 2.24:.1f}" rx="{rx:.1f}" fill="{d.soft(skin, 0.18, -0.1)}" '
                   f'opacity="0"/>')
    for side, sx in (("l", -1), ("r", 1)):
        x = cx + sx * ex
        out.append(f'<path id="{PFX}-brow-{side}" d="M{x - rx * 0.85:.1f},{ey - ry * 1.45 + (0 if sx < 0 else 0):.1f} '
                   f'Q{x:.1f},{ey - ry * 1.85:.1f} {x + rx * 0.85:.1f},{ey - ry * 1.45:.1f}" fill="none" stroke="{HAIR}" '
                   f'stroke-width="{s["brow"] * r / 70:.1f}" stroke-linecap="round"/>')
    out.append(f'<ellipse cx="{cx:.1f}" cy="{hy + r * 0.32:.1f}" rx="{r * 0.08:.1f}" ry="{r * 0.06:.1f}" fill="{shade(skin, -0.18)}"/>')
    my = hy + r * 0.55
    mw = r * 0.3
    out.append(f'<g id="{PFX}-mouth">'
               f'<path id="{PFX}-mouth-smile" d="M{cx - mw:.1f},{my - r * 0.04:.1f} Q{cx:.1f},{my + r * 0.2:.1f} {cx + mw:.1f},{my - r * 0.04:.1f}" '
               f'fill="none" stroke="{INK}" stroke-width="{r * 0.045:.1f}" stroke-linecap="round"/>'
               f'<g id="{PFX}-mouth-open" opacity="0">'
               f'<path d="M{cx - mw * 0.85:.1f},{my - r * 0.02:.1f} Q{cx:.1f},{my + r * 0.36:.1f} {cx + mw * 0.85:.1f},{my - r * 0.02:.1f} Z" fill="#6E2430"/>'
               f'<ellipse cx="{cx:.1f}" cy="{my + r * 0.17:.1f}" rx="{mw * 0.45:.1f}" ry="{r * 0.07:.1f}" fill="#E06A78"/>'
               + (f'<rect x="{cx - mw * 0.55:.1f}" y="{my - r * 0.02:.1f}" width="{mw * 0.42:.1f}" height="{r * 0.07:.1f}" fill="#FFF"/>'
                  f'<rect x="{cx + mw * 0.13:.1f}" y="{my - r * 0.02:.1f}" width="{mw * 0.42:.1f}" height="{r * 0.07:.1f}" fill="#FFF"/>'
                  if s.get("gap_tooth") else
                  f'<rect x="{cx - mw * 0.55:.1f}" y="{my - r * 0.02:.1f}" width="{mw * 1.1:.1f}" height="{r * 0.06:.1f}" fill="#FFF"/>')
               + "</g></g>")
    return "".join(out)


# ---------- animals ----------

def _dog() -> tuple[str, dict[str, Any]]:
    W, H = ANIMAL_VB
    d = _Defs()
    coat, dark = "#D4A256", "#9A6A32"
    out = [f'<ellipse cx="380" cy="582" rx="270" ry="18" fill="url(#{PFX}-shadow)"/>']
    piv: dict[str, list[float]] = {"tail": [175, 330], "head": [560, 300]}
    out.append(f'<g id="{PFX}-tail"><path d="M180,335 C110,300 95,230 120,190" fill="none" stroke="{d.soft(coat)}" '
               f'stroke-width="30" stroke-linecap="round"/></g>')
    for k, (x, side) in enumerate(((235, "bl"), (290, "bl2"), (470, "fl"), (525, "fl2"))):
        piv[f"leg-{side}"] = [x, 400]
        shadeleg = coat if k % 2 else shade(coat, -0.12)
        out.append(f'<g id="{PFX}-leg-{side}"><rect x="{x - 24}" y="390" width="48" height="180" rx="24" fill="{d.soft(shadeleg)}"/>'
                   f'<ellipse cx="{x + 8}" cy="568" rx="34" ry="16" fill="{d.soft(shade(coat, 0.1))}"/></g>')
    out.append(f'<g id="{PFX}-torso"><ellipse cx="370" cy="370" rx="230" ry="110" fill="{d.soft(coat)}"/>'
               f'<ellipse cx="520" cy="395" rx="62" ry="70" fill="{d.soft("#FFF8EE")}"/></g>')
    head = [f'<g id="{PFX}-head">']
    head.append(f'<g id="{PFX}-ear-l"><path d="M520,190 C470,200 455,290 490,330 C515,300 530,240 540,205 Z" fill="{d.soft(dark)}"/></g>')
    head.append(f'<rect x="525" y="300" width="80" height="22" rx="11" fill="#D23B30"/>'
                f'<circle cx="572" cy="330" r="14" fill="{d.soft("#E7B53C")}"/>')
    head.append(f'<ellipse cx="590" cy="215" rx="115" ry="105" fill="{d.soft(coat, 0.3)}"/>')
    head.append(f'<ellipse cx="680" cy="255" rx="70" ry="50" fill="{d.soft("#F3D9A8")}"/>')
    head.append(f'<ellipse cx="735" cy="232" rx="24" ry="18" fill="{d.soft("#1C1410", 0.35)}"/>')
    head.append(f'<g id="{PFX}-mouth"><path id="{PFX}-mouth-smile" d="M670,280 Q700,300 728,276" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
                f'<g id="{PFX}-mouth-open" opacity="0">'
                f'<path d="M672,282 Q705,345 730,280 Z" fill="#6E2430"/><ellipse cx="702" cy="318" rx="16" ry="20" fill="#E86B7A"/></g></g>')
    for side, x in (("l", 575), ("r", 640)):
        head.append(f'<g class="pv-eye" id="{PFX}-eye-{side}"><ellipse cx="{x}" cy="195" rx="27" ry="31" fill="#FFF"/>'
                    f'<circle cx="{x + 5}" cy="200" r="20" fill="{d.soft("#5A3418", 0.25, -0.35)}"/><circle cx="{x + 6}" cy="201" r="11" fill="#120A06"/>'
                    f'<circle cx="{x - 4}" cy="190" r="7" fill="#FFF"/></g>')
        head.append(f'<rect id="{PFX}-lid-{side}" x="{x - 30}" y="162" width="60" height="68" rx="28" fill="{d.soft(coat, 0.2)}" '
                    f'opacity="0"/>')
        head.append(f'<path id="{PFX}-brow-{side}" d="M{x - 22},150 Q{x},138 {x + 22},150" fill="none" stroke="{dark}" stroke-width="9" stroke-linecap="round"/>')
    head.append(f'<g id="{PFX}-ear-r"><path d="M630,125 C690,120 720,200 690,250 C670,215 650,170 615,140 Z" fill="{d.soft(shade(coat, -0.08))}"/></g>')
    head.append("</g>")
    out.append("".join(head))
    piv.update({"ear-l": [530, 200], "ear-r": [625, 135]})
    rig = {"kind": "dog", "viewBox": [W, H], "pivots": piv,
           "parts": ["head", "torso", "tail", "ear-l", "ear-r", "leg-bl", "leg-bl2", "leg-fl", "leg-fl2", "mouth",
                     "mouth-open", "lid-l", "lid-r", "brow-l", "brow-r"]}
    return _wrap(d, out, W, H, "charlie"), rig


def _cat() -> tuple[str, dict[str, Any]]:
    W, H = ANIMAL_VB
    d = _Defs()
    fur = "#2A2A30"
    out = [f'<ellipse cx="400" cy="584" rx="230" ry="16" fill="url(#{PFX}-shadow)"/>']
    piv: dict[str, list[float]] = {"tail": [215, 400], "head": [560, 360]}
    out.append(f'<g id="{PFX}-tail"><path d="M220,410 C120,400 90,300 140,200 C160,160 200,170 190,205" fill="none" '
               f'stroke="{d.soft(fur, 0.35)}" stroke-width="22" stroke-linecap="round"/></g>')
    for k, (x, side) in enumerate(((265, "bl"), (310, "bl2"), (490, "fl"), (530, "fl2"))):
        piv[f"leg-{side}"] = [x, 450]
        out.append(f'<g id="{PFX}-leg-{side}"><rect x="{x - 17}" y="440" width="34" height="135" rx="17" fill="{d.soft(fur, 0.3)}"/>'
                   f'<ellipse cx="{x + 5}" cy="571" rx="24" ry="13" fill="{d.soft("#F7F4EF")}"/></g>')
    out.append(f'<g id="{PFX}-torso"><ellipse cx="400" cy="430" rx="190" ry="78" fill="{d.soft(fur, 0.35)}"/></g>')
    head = [f'<g id="{PFX}-head">']
    for side, pts in (("l", "505,250 520,150 575,215"), ("r", "600,212 660,145 670,255")):
        head.append(f'<g id="{PFX}-ear-{side}"><polygon points="{pts}" fill="{d.soft(fur, 0.35)}" stroke="{d.soft(fur, 0.35)}" '
                    f'stroke-width="14" stroke-linejoin="round"/></g>')
    head.append(f'<ellipse cx="590" cy="290" rx="100" ry="88" fill="{d.soft(fur, 0.4)}"/>')
    head.append('<ellipse cx="572" cy="330" rx="30" ry="22" fill="#F7F4EF"/><ellipse cx="618" cy="330" rx="30" ry="22" fill="#F7F4EF"/>'
                '<path d="M588,312 L602,312 L595,322 Z" fill="#F29BAE"/>')
    for sx in (-1, 1):
        for k in (-1, 0, 1):
            head.append(f'<path d="M{595 + sx * 40},{330 + k * 8} l{sx * 70},{k * 12}" stroke="#E9E5DE" stroke-width="2.5" stroke-linecap="round"/>')
    head.append(f'<g id="{PFX}-mouth"><path id="{PFX}-mouth-smile" d="M582,342 Q595,350 608,342" fill="none" stroke="#C9C3BA" stroke-width="4" stroke-linecap="round"/>'
                f'<g id="{PFX}-mouth-open" opacity="0">'
                f'<path d="M583,342 Q595,372 607,342 Z" fill="#6E2430"/></g></g>')
    for side, x in (("l", 555), ("r", 632)):
        head.append(f'<g class="pv-eye" id="{PFX}-eye-{side}"><ellipse cx="{x}" cy="275" rx="25" ry="21" fill="{d.soft("#7ED957", 0.3, -0.3)}"/>'
                    f'<ellipse cx="{x}" cy="275" rx="6" ry="17" fill="#0C0C0C"/><circle cx="{x - 8}" cy="267" r="5" fill="#FFF"/></g>')
        head.append(f'<rect id="{PFX}-lid-{side}" x="{x - 28}" y="252" width="56" height="48" rx="22" fill="{d.soft(fur, 0.4)}" '
                    f'opacity="0"/>')
        head.append(f'<path id="{PFX}-brow-{side}" d="M{x - 18},244 Q{x},236 {x + 18},244" fill="none" stroke="#55555E" stroke-width="5" stroke-linecap="round"/>')
    head.append("</g>")
    out.append("".join(head))
    piv.update({"ear-l": [540, 230], "ear-r": [640, 228]})
    rig = {"kind": "cat", "viewBox": [W, H], "pivots": piv,
           "parts": ["head", "torso", "tail", "ear-l", "ear-r", "leg-bl", "leg-bl2", "leg-fl", "leg-fl2", "mouth",
                     "mouth-open", "lid-l", "lid-r", "brow-l", "brow-r"]}
    return _wrap(d, out, W, H, "daisy"), rig


def _wrap(d: _Defs, parts: list[str], W: int, H: int, cid: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%" '
            f'preserveAspectRatio="xMidYMax meet" data-character="{cid}" data-style="soft-3d-candidate">'
            f'{d.svg()}<g id="{PFX}-rig">{"".join(parts)}</g></svg>')


# ---------- public API ----------

def build_puppet(cid: str) -> tuple[str, dict[str, Any]]:
    """SVG text (ids prefixed with PFX) and its rig description for one character."""
    if cid in HUMANS:
        svg, rig = _human(cid, HUMANS[cid])
    elif cid == "charlie":
        svg, rig = _dog()
    elif cid == "daisy":
        svg, rig = _cat()
    else:
        raise KeyError(f"no puppet design for {cid!r}")
    rig.update(character=cid, style="soft-3d", status="CANDIDATE - owner approval required")
    return svg, rig


ALL = ["oliver", "emma", "sophie", "leo", "max", "charlie", "daisy"]


def write_candidates(root: Path, ids: list[str] | None = None) -> list[Path]:
    """Write puppet-candidate.svg and rig.json for each character. Never writes the approved puppet.svg."""
    written = []
    for cid in ids or ALL:
        svg, rig = build_puppet(cid)
        folder = root / "assets" / "characters" / cid
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "puppet-candidate.svg").write_text(svg, encoding="utf-8", newline="\n")
        (folder / "rig.json").write_text(json.dumps(rig, indent=2) + "\n", encoding="utf-8", newline="\n")
        written.append(folder / "puppet-candidate.svg")
    return written


def approve_puppet(root: Path, cid: str) -> Path:
    """OWNER ACTION ONLY: promote the reviewed candidate to the approved puppet.svg."""
    folder = root / "assets" / "characters" / cid
    cand = folder / "puppet-candidate.svg"
    if not cand.is_file():
        raise FileNotFoundError(f"{cand} does not exist; run `python -m poppyville puppets` first")
    shutil.copy2(cand, folder / "puppet.svg")
    return folder / "puppet.svg"


def inline(svg: str, prefix: str) -> str:
    """Make a puppet's ids unique on a page that holds several puppets."""
    return svg.replace(PFX, prefix)


def load_rig(root: Path, cid: str) -> dict[str, Any] | None:
    p = root / "assets" / "characters" / cid / "rig.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
