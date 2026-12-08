import copy

import pytest

from poppyville.costs import billed_seconds, estimate_episode_cost, monthly_projection, scenarios
from poppyville.storyboard import build_storyboard, group_into_clips, render_storyboard_markdown


def test_storyboard_covers_every_shot_and_the_full_runtime(ep1, bible, locations):
    sb = build_storyboard(ep1, bible, locations)
    assert sb["summary"]["shots"] == 15
    assert sb["summary"]["total_shot_seconds"] == pytest.approx(ep1["duration_seconds"])
    assert sb["shots"][0]["start"] == 0 and sb["shots"][-1]["end"] == ep1["duration_seconds"]


def test_prompt_expansion_uses_locked_character_descriptions(ep1, bible, locations):
    sb = build_storyboard(ep1, bible, locations)
    for sh in sb["shots"]:
        assert "@" not in sh["prompt"]
        assert bible["style_block"] in sh["prompt"]
        assert "Vertical 9:16" in sh["prompt"]
    shot = next(s for s in sb["shots"] if s["shot_id"] == "001-01")
    assert bible["characters"]["charlie"]["prompt_tag"] in shot["prompt"]
    assert bible["characters"]["daisy"]["prompt_tag"] in shot["prompt"]
    assert "no fantasy or magical elements" in shot["negative_prompt"]


def test_character_description_is_given_once_then_the_name(bible, locations, ep1):
    sb = build_storyboard(ep1, bible, locations)
    shot = next(s for s in sb["shots"] if s["shot_id"] == "001-13")
    tag = bible["characters"]["oliver"]["prompt_tag"]
    assert shot["prompt"].count(tag) == 1


def test_group_shots_flagged_when_references_exceed_limit(ep1, bible, locations):
    sb = build_storyboard(ep1, bible, locations, max_reference_slots=3)
    assert set(sb["summary"]["shots_over_reference_limit"]) == {"001-02", "001-12", "001-15"}
    sb7 = build_storyboard(ep1, bible, locations, max_reference_slots=7)
    assert sb7["summary"]["shots_over_reference_limit"] == []


def test_missing_reference_images_are_reported_not_hidden(ep1, bible, locations, tmp_path):
    sb = build_storyboard(ep1, bible, locations, root=tmp_path)
    assert len(sb["summary"]["missing_reference_images"]) == 14  # 7 characters x front + three-quarter
    # once a reference sheet exists, it stops being reported
    p = tmp_path / bible["characters"]["oliver"]["reference_assets"]["front"]
    p.parent.mkdir(parents=True)
    p.write_bytes(b"png")
    sb2 = build_storyboard(ep1, bible, locations, root=tmp_path)
    assert len(sb2["summary"]["missing_reference_images"]) == 13


def test_clips_respect_max_length_and_scene_boundaries(ep1, bible, locations):
    sb = build_storyboard(ep1, bible, locations, max_clip_seconds=8)
    assert all(c["duration"] <= 8 + 1e-9 for c in sb["clips"])
    covered = [sid for c in sb["clips"] for sid in c["shot_ids"]]
    assert covered == [s["shot_id"] for s in sb["shots"]]
    by_id = {s["shot_id"]: s for s in sb["shots"]}
    for c in sb["clips"]:
        assert len({by_id[sid]["scene_no"] for sid in c["shot_ids"]}) == 1


def test_group_into_clips_max_shots():
    shots = [{"shot_id": str(i), "scene_no": 1, "start": i, "end": i + 1, "duration": 1.0, "characters": ["sophie"]} for i in range(6)]
    clips = group_into_clips(shots, 15, max_shots=2)
    assert [len(c["shot_ids"]) for c in clips] == [2, 2, 2]


def test_storyboard_markdown_mentions_risks(ep1, bible, locations):
    md = render_storyboard_markdown(build_storyboard(ep1, bible, locations))
    assert "Reference-limit warnings" in md and "do not exist yet" in md


# ---- cost estimator ---------------------------------------------------------------------------
def test_billed_seconds_rounding(pricing):
    veo = pricing["video_models"]["veo-3.1-lite-1080p"]
    kling = pricing["video_models"]["kling-3.0-omni-1080p"]
    assert billed_seconds(2.5, veo) == 4 and billed_seconds(4.5, veo) == 6 and billed_seconds(8, veo) == 8
    assert billed_seconds(2.5, kling) == 3 and billed_seconds(1.0, kling) == 3 and billed_seconds(20, kling) == 15


def test_estimate_arithmetic(ep1, bible, locations, pricing):
    sb = build_storyboard(ep1, bible, locations)
    est = estimate_episode_cost(sb, "veo-3.1-lite-1080p", pricing, attempts=3)
    assert est["clips"] == 15  # single-shot model: every shot is a clip
    assert est["video_usd"] == pytest.approx(est["billed_seconds_per_attempt"] * 0.08 * 3, abs=0.01)
    assert est["total_usd"] >= est["video_usd"]
    assert est["billing_waste_pct"] > 30  # many 2-3 s shots are billed as 4 s minimum


def test_multi_shot_model_wastes_less_than_single_shot(ep1, bible, locations, pricing):
    sb = build_storyboard(ep1, bible, locations)
    k = estimate_episode_cost(sb, "kling-3.0-omni-1080p", pricing)
    v = estimate_episode_cost(sb, "veo-3.1-lite-1080p", pricing)
    assert k["billing_waste_pct"] < v["billing_waste_pct"]


def test_scenarios_scale_with_attempts(ep1, bible, locations, pricing):
    sb = build_storyboard(ep1, bible, locations)
    rows = scenarios(sb, pricing)
    assert len(rows) == len(pricing["video_models"])
    for r in rows:
        assert r["x2"] < r["x3"] < r["x5"]


def test_monthly_projection():
    m = monthly_projection(14.0, 3, fixed_monthly_usd=40)
    assert m["episodes"] == 90 and m["variable_usd"] == 1260.0 and m["total_usd"] == 1300.0


# ---- generated character bible ---------------------------------------------------------------
def test_character_bible_markdown_covers_all_characters_and_flags_proposals(bible):
    from poppyville.bible_docs import render_character_bible_md
    md = render_character_bible_md(bible)
    for c in bible["characters"].values():
        assert f"## {c['name']} -" in md and c["prompt_tag"] in md
    assert "PROPOSED" in md and "not yet designed or approved" in md
    assert "| Oliver | 100 |" in md and "| Daisy | 15 |" in md
    assert "| Max | 38 | 3 |" in md and "| Charlie | 27 | no speech |" in md


def test_neighbourhood_markdown_lists_every_location(locations):
    from poppyville.bible_docs import render_neighbourhood_md
    md = render_neighbourhood_md(locations)
    for lid, loc in locations.items():
        assert f"`{lid}`" in md and loc["name"] in md
    assert "No magical kingdom" in md
