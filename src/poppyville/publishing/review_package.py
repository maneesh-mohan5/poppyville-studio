"""Create the review package skeleton for an episode (script, captions, title, description, category).

WORKING for the parts that can be produced from the script today. The video, thumbnail, QC report,
copyright check and proposed publish date must still be added later; `package_status` reports what is missing.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..editing.captions import build_captions, to_srt
from ..io_utils import save_json
from ..script_writer.render import render_markdown


def init_review_package(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                        category_labels: dict[str, str], review_root: str | Path, stage: str = "pending") -> Path:
    pkg = Path(review_root) / stage / ep["episode_id"]
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "script.md").write_text(render_markdown(ep, bible, locations, category_labels), encoding="utf-8")
    (pkg / "captions.srt").write_text(to_srt(build_captions(ep)), encoding="utf-8")
    sources = "\n".join(f"- {s.get('publisher')}: {s.get('url')}" for s in ep.get("sources") or [])
    description = (f"{ep['summary']}\n\nSources:\n{sources}\n\n"
                   "Poppyville: an original animated channel of true stories, science and quizzes.")
    save_json(pkg / "manifest.json", {
        "episode_id": ep["episode_id"],
        "items": {
            "final_mp4": None, "script": "script.md", "thumbnail": None,
            "title": f"{ep['title']} | Poppyville", "description": description,
            "captions": "captions.srt", "content_category": category_labels.get(ep["category"], ep["category"]),
            "qc_report": None, "copyright_check": None, "proposed_publish_date": None,
        },
    })
    return pkg
