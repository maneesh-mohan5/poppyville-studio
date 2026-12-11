"""Research dossier checks (WORKING): every factual claim in a general-audience video must be backed by sources.

A dossier is a small JSON file next to the script:

    {"video_id": "GX-0001",
     "claims": [{"id": "c1", "claim": "...", "confidence": "established",
                 "sources": [{"url": "https://...", "publisher": "...", "date": "2024-05-01",
                              "accessed": "2026-12-09", "evidence": "short snippet", "reliability": "..."}]}]}

`confidence` is one of established / uncertain / disputed. Uncertain or disputed claims may be used only if the
narration says so; the checker warns about them so a human looks. Evidence snippets stay short (no copying of
articles), and a dossier never replaces human review.
"""
from __future__ import annotations

import re
from typing import Any

from ..quality_control import Report

CONFIDENCE = ("established", "uncertain", "disputed")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MAX_EVIDENCE_CHARS = 300


def validate_research(dossier: dict[str, Any], report: Report | None = None) -> Report:
    rep = report or Report(f"research {dossier.get('video_id', '?')}")
    claims = dossier.get("claims")
    if not isinstance(claims, list) or not claims:
        rep.error("E_RESEARCH_EMPTY", "the research dossier has no claims")
        return rep
    seen: set[str] = set()
    for i, c in enumerate(claims):
        where = f"claims[{i}]"
        cid = c.get("id")
        if not cid:
            rep.error("E_CLAIM_ID", "claim has no id", where)
        elif cid in seen:
            rep.error("E_CLAIM_DUP", f"claim id {cid!r} is used twice", where)
        seen.add(cid)
        if not str(c.get("claim", "")).strip():
            rep.error("E_CLAIM_TEXT", "claim has no text", where)
        conf = c.get("confidence")
        if conf not in CONFIDENCE:
            rep.error("E_CLAIM_CONFIDENCE", f"confidence must be one of {CONFIDENCE}", where)
        elif conf != "established":
            rep.warn("W_CLAIM_NOT_ESTABLISHED", f"claim {cid!r} is {conf}: the narration must say so", where)
        sources = c.get("sources") or []
        if not sources:
            rep.error("E_CLAIM_NO_SOURCE", f"claim {cid!r} has no source", where)
        for j, s in enumerate(sources):
            sw = f"{where}.sources[{j}]"
            if not str(s.get("url", "")).startswith(("https://", "http://")):
                rep.error("E_SOURCE_URL", "source needs a web address (http/https)", sw)
            if not str(s.get("publisher", "")).strip():
                rep.error("E_SOURCE_PUBLISHER", "source needs a publisher", sw)
            if not ISO_DATE.match(str(s.get("accessed", ""))):
                rep.error("E_SOURCE_ACCESSED", "source needs the date it was read, as YYYY-MM-DD", sw)
            if len(str(s.get("evidence", ""))) > MAX_EVIDENCE_CHARS:
                rep.error("E_SOURCE_EVIDENCE_LONG", f"evidence snippet over {MAX_EVIDENCE_CHARS} characters: "
                          "summarise, do not copy", sw)
    return rep


def claim_ids(dossier: dict[str, Any] | None) -> set[str]:
    return {c.get("id") for c in (dossier or {}).get("claims", []) if c.get("id")}
