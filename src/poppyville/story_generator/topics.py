"""Pick the next topics from the topic bank (WORKING, tested).

Skips topics already used or too close to a used topic, respects the structure and category cool-downs, and
spreads the picks so two neighbours never share a structure (variety is what keeps a channel monetisable).
"""
from __future__ import annotations

from typing import Any

from .novelty import jaccard


def free_topics(bank: list[dict[str, Any]], history: list[dict[str, Any]], rules: dict[str, Any], n: int = 10) -> list[dict[str, Any]]:
    used = sorted(history, key=lambda h: h.get("number", 0))
    limit = rules["similarity"]["topic_jaccard"]
    pool = [t for t in bank if t.get("status", "open") == "open"
            and t.get("structure") in rules["structures"] and t.get("category") in rules["category_allocation"]
            and not any(jaccard(t["topic"], h.get("topic", "")) >= limit for h in used)]
    recent = [h.get("structure") for h in used]
    recent_cat = [h.get("category") for h in used]
    cd_s, cd_c = rules["cooldowns"]["structure"], rules["cooldowns"]["category"]
    picks: list[dict[str, Any]] = []
    while pool and len(picks) < n:
        def ok(t: dict[str, Any]) -> bool:
            s_window = (recent + [p["structure"] for p in picks])[-(cd_s["window"]):]
            c_window = (recent_cat + [p["category"] for p in picks])[-(cd_c["window"]):]
            return s_window.count(t["structure"]) < cd_s["max_in_window"] and c_window.count(t["category"]) < cd_c["max_in_window"]
        nxt = next((t for t in pool if ok(t)), None)
        if nxt is None:
            break
        picks.append(nxt)
        pool.remove(nxt)
    return picks
