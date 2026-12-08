import copy
import json

from poppyville.editing import build_captions, to_srt
from poppyville.script_writer import build_script_prompt, generate_script, render_markdown
from poppyville.story_generator.llm import FakeClient


def test_render_markdown_has_all_required_script_elements(ep1, bible, locations, rules):
    md = render_markdown(ep1, bible, locations, rules["category_labels"])
    for needle in ["Episode ID", "Episode number", "Content category", "Target age group", "Duration",
                   "Story objective", "Characters appearing", "Location", "Opening hook", "Dialogue",
                   "Facial expressions", "Camera", "Sound effects", "Background music instructions",
                   "Animation prompt", "Ending", "Takeaway", "Scene-by-scene"]:
        assert needle in md, needle
    assert "Family comedy and everyday stories" in md
    assert "Me too!" in md and "001-15" in md


def test_render_marks_educational_claims_for_human_check(ep2, bible, locations, rules):
    md = render_markdown(ep2, bible, locations, rules["category_labels"])
    assert "must fact-check" in md


def test_prompt_contains_only_the_cast_in_the_brief(bible, locations, rules):
    brief = {"episode_id": "PV-004", "number": 4, "category": "pets_animals", "location": "backyard",
             "characters": ["charlie", "leo"]}
    system, user = build_script_prompt(brief, bible, locations, rules, [])
    cast_block = user.split("Cast (locked")[1].split("Location '")[0]
    assert '"charlie": {' in cast_block and '"leo": {' in cast_block
    for absent in ("daisy", "emma", "oliver", "sophie", "max"):  # only the brief's cast is described (keeps prompts small)
        assert f'"{absent}": {{' not in cast_block
    assert "no magic or fantasy" in user and "JSON" in user


BRIEF = {"episode_id": "PV-099", "number": 99, "category": "family_comedy", "location": "kitchen",
         "characters": ["oliver", "emma", "sophie", "leo", "max", "charlie", "daisy"]}


def novel(ep):
    ep = copy.deepcopy(ep)
    ep["episode_id"], ep["number"] = "PV-099", 99
    return ep


def test_generate_script_accepts_valid_first_try(ep1, bible, locations, rules):
    llm = FakeClient([json.dumps(novel(ep1))])
    res = generate_script(llm, BRIEF, bible, locations, rules, [])
    assert res.ok and res.attempts == 1 and res.episode["episode_id"] == "PV-099"


def test_generate_script_handles_code_fences(ep1, bible, locations, rules):
    llm = FakeClient(["Here you go:\n```json\n" + json.dumps(novel(ep1)) + "\n```"])
    assert generate_script(llm, BRIEF, bible, locations, rules, []).ok


def test_generate_script_repairs_after_validation_errors(ep1, bible, locations, rules):
    bad = novel(ep1)
    bad["scenes"][1]["shots"][1]["dialogue"][0]["line"] = "That is stupid!"
    llm = FakeClient([json.dumps(bad), json.dumps(novel(ep1))])
    res = generate_script(llm, BRIEF, bible, locations, rules, [])
    assert res.ok and res.attempts == 2
    assert "E_BANNED_WORD" in llm.calls[1][1]  # the repair prompt quoted the validator errors


def test_generate_script_recovers_from_non_json(ep1, bible, locations, rules):
    llm = FakeClient(["Sorry, here is a story in prose", json.dumps(novel(ep1))])
    res = generate_script(llm, BRIEF, bible, locations, rules, [])
    assert res.ok and res.attempts == 2


def test_generate_script_gives_up_after_repairs(ep1, bible, locations, rules):
    bad = novel(ep1)
    bad["aspect_ratio"] = "16:9"
    llm = FakeClient([json.dumps(bad)] * 3)
    res = generate_script(llm, BRIEF, bible, locations, rules, [], max_repairs=2)
    assert not res.ok and res.attempts == 3 and res.error


def test_generate_script_rejects_a_repeat_of_history(ep1, bible, locations, rules):
    from poppyville.story_generator import fingerprint
    hist = [fingerprint(ep1)]
    llm = FakeClient([json.dumps(novel(ep1))] * 3)
    res = generate_script(llm, BRIEF, bible, locations, rules, hist)
    assert not res.ok and "E_REPEAT_JOKE" in res.report.codes()


# ---- captions -------------------------------------------------------------------------------
def test_captions_stay_inside_their_shots_and_do_not_overlap(ep1):
    caps = build_captions(ep1)
    assert len(caps) == sum(len(sh["dialogue"]) for sc in ep1["scenes"] for sh in sc["shots"])
    for a, b in zip(caps, caps[1:]):
        assert a["end"] <= b["start"] + 1e-9
    for c in caps:
        assert c["start"] < c["end"]
    shots = {(sh["start"], sh["end"]) for sc in ep1["scenes"] for sh in sc["shots"]}
    for c in caps:
        assert any(s <= c["start"] and c["end"] <= e for s, e in shots)


def test_srt_format(ep1):
    srt = to_srt(build_captions(ep1))
    first = srt.split("\n\n")[0].splitlines()
    assert first[0] == "1" and "-->" in first[1] and first[1].count(":") == 4 and "," in first[1]
    assert "Pancakes, please!" in srt
