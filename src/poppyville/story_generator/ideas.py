"""Story idea generator and weekly content planner.

WORKING (planner, deterministic, tested): chooses which category/location/lead/topic each upcoming slot
should use so the channel tracks the target allocation and avoids repetition.
PROTOTYPE (LLM part): `generate_ideas` builds a compact brief and asks an LLM for ideas; tested with a fake
client only.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from typing import Any

from ..quality_control.report import Report
from .llm import LLMClient
from .novelty import check_novelty, fingerprint

MAIN_CAST = ["oliver", "emma", "sophie", "leo", "max", "charlie", "daisy"]


def target_counts(n: int, allocation: dict[str, int]) -> dict[str, int]:
    """Largest-remainder apportionment of n slots across the allocation percentages."""
    total = sum(allocation.values())
    raw = {k: n * v / total for k, v in allocation.items()}
    counts = {k: int(x) for k, x in raw.items()}
    left = n - sum(counts.values())
    for k in sorted(raw, key=lambda k: (-(raw[k] - counts[k]), -allocation[k], k))[:left]:
        counts[k] += 1
    return counts


def _lru(options: list[str], recent: list[str]) -> str:
    """Least-recently-used option (never used wins; ties keep list order)."""
    def last_index(o: str) -> int:
        for i in range(len(recent) - 1, -1, -1):
            if recent[i] == o:
                return i
        return -1
    return min(options, key=lambda o: (last_index(o), options.index(o)))


def _violates(value: str | None, recent: list[str | None], rule: dict[str, Any]) -> bool:
    """True if using `value` now would break a cool-down rule (window / max_in_window)."""
    return value is not None and sum(1 for v in recent[-rule["window"]:] if v == value) >= rule["max_in_window"]


def plan_next_slots(history: list[dict[str, Any]], rules: dict[str, Any], n: int,
                    idea_seeds: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Plan the next n slots. `history` is the list of episode records (story database)."""
    alloc = rules["category_allocation"]
    total_alloc = sum(alloc.values())
    ordered = sorted(history, key=lambda h: h.get("number", 0))
    counts = Counter(h["category"] for h in ordered)
    recent_locations = [h.get("location") for h in ordered]
    recent_leads = [h.get("lead_character") for h in ordered if h.get("lead_character")]
    used_topics = {h["educational_topic"] for h in ordered if h.get("educational_topic")}
    prev_cat = ordered[-1]["category"] if ordered else None
    used_seed_ids = {s["id"] for s in (idea_seeds or []) if s.get("status") != "seed"}
    next_no = (ordered[-1]["number"] + 1) if ordered else 1

    cooldowns = rules["cooldowns"]
    slots: list[dict[str, Any]] = []
    for i in range(n):
        projected = len(ordered) + i + 1
        deficits = {c: alloc[c] / total_alloc * projected - counts[c] for c in alloc}
        candidates = sorted(deficits, key=lambda c: (-deficits[c], -alloc[c], c))
        cat = next((c for c in candidates if c != prev_cat), candidates[0])
        counts[cat] += 1
        prev_cat = cat

        seed = next((s for s in (idea_seeds or [])
                     if s["category"] == cat and s["id"] not in used_seed_ids and not s.get("requires_new_location")
                     and (s.get("topic") is None or s.get("topic") not in used_topics)), None)
        overrides: list[str] = []
        if seed:
            used_seed_ids.add(seed["id"])
            loc = seed.get("location") or _lru(rules["category_locations"][cat], recent_locations)
            if _violates(loc, recent_locations, cooldowns["location"]):
                alts = [x for x in rules["category_locations"][cat] if not _violates(x, recent_locations, cooldowns["location"])]
                if alts:
                    overrides.append(f"location {loc} -> {_lru(alts, recent_locations)} (cool-down)")
                    loc = _lru(alts, recent_locations)
            lead = seed.get("lead") or _lru(rules["category_leads"][cat], recent_leads)
            if _violates(lead, recent_leads, cooldowns["lead_character"]):
                alts = [x for x in rules["category_leads"][cat] if not _violates(x, recent_leads, cooldowns["lead_character"])]
                if alts:
                    overrides.append(f"lead {lead} -> {_lru(alts, recent_leads)} (cool-down)")
                    lead = _lru(alts, recent_leads)
            topic = seed.get("topic")
        else:
            loc = _lru(rules["category_locations"][cat], recent_locations)
            lead = _lru(rules["category_leads"][cat], recent_leads)
            topic = next((t for t in rules["educational_topic_bank"].get(cat, []) if t not in used_topics), None)
        recent_locations.append(loc)
        recent_leads.append(lead)
        if topic:
            used_topics.add(topic)
        slots.append({
            "slot_no": i + 1,
            "episode_number": next_no + i,
            "category": cat,
            "suggested_location": loc,
            "suggested_lead": lead,
            "suggested_topic": topic,
            "seed_idea_id": seed["id"] if seed else None,
            "overrides": overrides,
            "status": "planned",
        })
    return slots


def history_digest(history: list[dict[str, Any]], last: int = 12) -> str:
    """Compact history summary for prompts (keeps LLM prompts small)."""
    lines = []
    for h in sorted(history, key=lambda h: h.get("number", 0))[-last:]:
        lines.append(f"{h['episode_id']} '{h['title']}' [{h['category']}] loc={h.get('location')} "
                     f"cast={','.join(h.get('characters', []))} ending={h.get('ending_type')} "
                     f"topic={h.get('educational_topic')} conflict={h.get('main_conflict')}")
    return "\n".join(lines) or "(no episodes yet)"


IDEA_SCHEMA = (
    '[{"title": str, "category": str, "location": str (a location id), "characters": [ids], "lead_character": id, '
    '"educational_topic": str|null, "main_conflict": str, "jokes": [str, str], "ending_type": str, "premise": str (2 sentences)}]'
)


def build_idea_prompt(slot: dict[str, Any], bible: dict[str, Any], rules: dict[str, Any],
                      history: list[dict[str, Any]], count: int = 3) -> tuple[str, str]:
    system = (
        "You are the head writer of Poppyville, an original children's 3D cartoon (YouTube Shorts, 30-60 s, ages 2-8). "
        "Stories are grounded everyday life: no magic, no fantasy, no villains, no mean humour. Entertainment first, "
        "learning woven in. Every idea must be a complete, self-contained mini-story. Reply with JSON only."
    )
    cast = {cid: {"role": c["role"], "age": c["age"], "personality": c["personality"]}
            for cid, c in bible["characters"].items()}
    user = (
        f"Propose {count} different story ideas for this slot.\n"
        f"Slot: category={slot['category']}, suggested location={slot['suggested_location']}, "
        f"suggested lead={slot['suggested_lead']}, educational topic={slot.get('suggested_topic')}.\n"
        f"Cast (locked): {json.dumps(cast)}\n"
        f"Recent episodes (avoid repeating conflicts, jokes, endings, locations, character combinations):\n"
        f"{history_digest(history)}\n"
        f"Output JSON matching: {IDEA_SCHEMA}"
    )
    return system, user


def _extract_json(text: str) -> Any:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.S)
    if fence:
        text = fence.group(1).strip()
    start = min([i for i in (text.find("["), text.find("{")) if i != -1], default=-1)
    if start == -1:
        raise ValueError("no JSON found in LLM response")
    return json.loads(text[start:])


def generate_ideas(llm: LLMClient, slot: dict[str, Any], bible: dict[str, Any], rules: dict[str, Any],
                   history: list[dict[str, Any]], count: int = 3) -> list[dict[str, Any]]:
    """Ask the LLM for ideas, then screen each with the novelty checks. Returns ideas with a 'novelty' report."""
    system, user = build_idea_prompt(slot, bible, rules, history, count)
    raw = _extract_json(llm.complete(system, user, max_tokens=3000))
    ideas = raw if isinstance(raw, list) else raw.get("ideas", [])
    next_no = max([h.get("number", 0) for h in history], default=0) + 1
    out = []
    for idea in ideas:
        fp = fingerprint({
            "episode_id": None, "number": next_no, "title": idea.get("title"), "category": idea.get("category"),
            "characters": idea.get("characters", []), "location": idea.get("location"),
            "main_conflict": idea.get("main_conflict", ""), "jokes": idea.get("jokes", []),
            "ending_type": idea.get("ending_type"), "educational_topic": idea.get("educational_topic"),
            "scenes": [],
        })
        fp["lead_character"] = idea.get("lead_character") or fp["lead_character"]
        rep: Report = check_novelty(fp, history, rules)
        out.append({**idea, "novelty": rep.to_dict()})
    return out
