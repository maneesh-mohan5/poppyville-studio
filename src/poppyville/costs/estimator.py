"""Production cost estimator.

WORKING arithmetic (tested). The INPUTS are estimates: prices come from config/pricing.json (verify before
buying) and 'attempts per kept second' is an assumption until the visual-quality test measures it.

Billing model: video APIs bill per generated second. Single-shot models (Veo, Runway) bill every shot as its own
clip rounded UP to an allowed length (e.g. 4/6/8 s for Veo), so many short shots waste billed seconds.
Multi-shot models (Kling) let several shots share one clip.
"""
from __future__ import annotations

import math
from typing import Any

from ..storyboard.builder import group_into_clips


def billed_seconds(duration: float, spec: dict[str, Any]) -> float:
    d = spec["durations"]
    if isinstance(d, list):
        fits = [x for x in d if x >= duration - 1e-9]
        return float(min(fits) if fits else max(d))
    return float(min(max(math.ceil(duration - 1e-9), d["min"]), d["max"]))


def plan_clips(storyboard: dict[str, Any], spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Clips as this model would generate them."""
    if spec.get("multi_shot"):
        max_s = spec["durations"]["max"] if isinstance(spec["durations"], dict) else max(spec["durations"])
        return group_into_clips(storyboard["shots"], float(max_s), spec.get("max_shots_per_clip"))
    return group_into_clips(storyboard["shots"], 0.0)  # every shot is its own clip


def estimate_episode_cost(storyboard: dict[str, Any], model_key: str, pricing: dict[str, Any],
                          attempts: float | None = None) -> dict[str, Any]:
    spec = pricing["video_models"][model_key]
    attempts = attempts if attempts is not None else pricing["assumptions"]["attempts_per_kept_second_default"]
    clips = plan_clips(storyboard, spec)
    billed = sum(billed_seconds(c["duration"], spec) for c in clips)
    kept = sum(s["duration"] for s in storyboard["shots"])
    video_usd = billed * spec["price_per_second"] * attempts
    chars = sum(len(d["line"]) for s in storyboard["shots"] for d in s["dialogue"])
    voice_usd = chars / 1000 * pricing["voice"]["elevenlabs-tts-api"]["price_per_1k_characters"] * attempts
    return {
        "episode_id": storyboard["episode_id"], "model": model_key, "model_name": spec["model"],
        "kept_seconds": round(kept, 2), "clips": len(clips), "billed_seconds_per_attempt": billed,
        "billing_waste_pct": round((billed / kept - 1) * 100, 1) if kept else 0.0,
        "attempts": attempts, "price_per_second": spec["price_per_second"],
        "video_usd": round(video_usd, 2), "dialogue_chars": chars, "voice_usd": round(voice_usd, 3),
        "total_usd": round(video_usd + voice_usd, 2),
        "excluded": ["music and sound effects (monthly subscription)", "thumbnail", "local editing (ffmpeg, free)",
                     "storage", "owner and developer time"],
    }


def scenarios(storyboard: dict[str, Any], pricing: dict[str, Any],
              attempts_list: tuple[float, ...] = (2.0, 3.0, 5.0)) -> list[dict[str, Any]]:
    rows = []
    for key in pricing["video_models"]:
        row: dict[str, Any] = {"model": key}
        for a in attempts_list:
            row[f"x{a:g}"] = estimate_episode_cost(storyboard, key, pricing, a)["total_usd"]
        rows.append(row)
    return rows


def monthly_projection(per_episode_usd: float, episodes_per_day: float, fixed_monthly_usd: float = 0.0,
                       days: int = 30) -> dict[str, float]:
    episodes = episodes_per_day * days
    return {"episodes": episodes, "variable_usd": round(per_episode_usd * episodes, 2),
            "fixed_usd": round(fixed_monthly_usd, 2), "total_usd": round(per_episode_usd * episodes + fixed_monthly_usd, 2)}
