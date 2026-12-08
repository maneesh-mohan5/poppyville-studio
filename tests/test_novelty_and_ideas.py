import copy
import json
from pathlib import Path

from poppyville.story_generator import check_novelty, fingerprint, plan_next_slots, target_counts
from poppyville.story_generator.ideas import generate_ideas
from poppyville.story_generator.llm import FakeClient
from poppyville.io_utils import load_json


def history_of(*eps):
    return [fingerprint(e) for e in eps]


def test_pilots_do_not_repeat_each_other(ep1, ep2, ep3, rules):
    hist = history_of(ep1, ep2)
    rep = check_novelty(ep3, hist, rules)
    assert rep.ok, rep.format()


def test_kitchen_twice_in_three_is_allowed_by_rules(ep1, ep2, ep3, rules):
    rep = check_novelty(ep3, history_of(ep1, ep2), rules)
    assert "W_REPEAT_LOCATION" not in rep.codes()


def test_location_cooldown_warns(ep1, ep3, rules):
    hist = []
    for n in range(1, 3):
        h = fingerprint(ep1)
        h.update(episode_id=f"PV-9{n}", number=n, jokes=[f"unique joke {n} zebra{n}"], main_conflict=f"conflict {n} unique{n}")
        hist.append(h)
    cand = copy.deepcopy(ep3)
    cand["number"], cand["episode_id"] = 3, "PV-93"
    assert "W_REPEAT_LOCATION" in check_novelty(cand, hist, rules).codes()


def test_duplicate_joke_is_an_error(ep1, rules):
    hist = history_of(ep1)
    cand = copy.deepcopy(ep1)
    cand["episode_id"], cand["number"] = "PV-050", 50
    rep = check_novelty(cand, hist, rules)
    assert "E_REPEAT_JOKE" in rep.codes() and "E_REPEAT_CONFLICT" in rep.codes() and not rep.ok


def test_educational_topic_cooldown_is_an_error(ep2, ep3, rules):
    hist = history_of(ep2)
    cand = copy.deepcopy(ep3)
    cand["educational_topic"] = ep2["educational_topic"]
    cand["number"] = 3
    assert "E_REPEAT_EDUCATIONAL_TOPIC" in check_novelty(cand, hist, rules).codes()


def test_target_counts_largest_remainder(rules):
    for n in (7, 20, 21, 100):
        c = target_counts(n, rules["category_allocation"])
        assert sum(c.values()) == n
    c = target_counts(100, rules["category_allocation"])
    assert c == rules["category_allocation"]
    c21 = target_counts(21, rules["category_allocation"])
    assert c21["family_comedy"] == 6 and c21["festivals_occasions"] == 1  # 5.25 floors to 5, +1 leftover seat to the largest remainder


def test_plan_matches_allocation_and_avoids_back_to_back_categories(rules):
    slots = plan_next_slots([], rules, 40)
    cats = [s["category"] for s in slots]
    assert all(a != b for a, b in zip(cats, cats[1:]))
    expected = target_counts(40, rules["category_allocation"])
    for cat, want in expected.items():
        assert abs(cats.count(cat) - want) <= 1, (cat, cats.count(cat), want)


def test_plan_respects_lead_and_location_cooldowns(rules):
    root = Path(__file__).resolve().parents[1]
    seeds = load_json(root / "stories/story-ideas.json")["ideas"]
    slots = plan_next_slots([], rules, 30, seeds)
    cd = rules["cooldowns"]
    for key, rule in (("suggested_lead", cd["lead_character"]), ("suggested_location", cd["location"])):
        vals = [s[key] for s in slots]
        for i, v in enumerate(vals):
            window = vals[max(0, i - rule["window"]):i]
            assert window.count(v) < rule["max_in_window"] + 1, (key, i, v)
    assert len({s["suggested_lead"] for s in slots}) >= 5


def test_plan_continues_numbering_and_balances_against_history(ep1, ep2, ep3, rules):
    hist = history_of(ep1, ep2, ep3)
    slots = plan_next_slots(hist, rules, 5)
    assert slots[0]["episode_number"] == 4
    assert slots[0]["category"] != "educational"  # educational is over-represented after two pilots


def test_plan_uses_seed_metadata_and_skips_seeds_needing_new_locations(rules):
    seeds = [
        {"id": "S1", "status": "seed", "category": "pets_animals", "location": "kitchen", "lead": "daisy", "topic": None, "requires_new_location": "farm"},
        {"id": "S2", "status": "seed", "category": "pets_animals", "location": "living_room", "lead": "charlie", "topic": None},
    ]
    slots = plan_next_slots([], rules, 6, seeds)
    pets = [s for s in slots if s["category"] == "pets_animals"]
    assert pets[0]["seed_idea_id"] == "S2" and pets[0]["suggested_location"] == "living_room"
    assert all(s["seed_idea_id"] != "S1" for s in slots)


def test_generate_ideas_screens_with_novelty(ep1, bible, rules):
    hist = history_of(ep1)
    llm = FakeClient([json.dumps([
        {"title": "Fresh idea", "category": "pets_animals", "location": "backyard", "characters": ["charlie", "leo"],
         "lead_character": "charlie", "educational_topic": "feeding pets",
         "main_conflict": "Charlie digs a hole to bury a sock", "jokes": ["Charlie buries Dad's slipper"], "ending_type": "found_slipper"},
        {"title": "Copycat", "category": "family_comedy", "location": "kitchen", "characters": ["oliver"],
         "lead_character": "oliver", "educational_topic": None, "main_conflict": ep1["main_conflict"],
         "jokes": list(ep1["jokes"]), "ending_type": "x"},
    ])])
    slot = plan_next_slots(hist, rules, 1)[0]
    ideas = generate_ideas(llm, slot, bible, rules, hist)
    assert ideas[0]["novelty"]["ok"] is True
    assert ideas[1]["novelty"]["ok"] is False
    assert "Cast (locked)" in llm.calls[0][1]
