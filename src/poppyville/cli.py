"""Command-line interface:  python -m poppyville <command> ...

Nothing here spends money, calls a paid API, or uploads anything.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config
from .costs import estimate_episode_cost, scenarios
from .editing import build_captions, to_srt
from .io_utils import load_json, save_json
from .paths import repo_root
from .publishing import (check_publishable, init_review_package, load_controls, package_status)
from .quality_control import validate_episode
from .script_writer import render_markdown
from .story_generator import check_novelty, plan_next_slots
from .storyboard import build_storyboard
from .storyboard.builder import render_storyboard_markdown
from .tracker import EpisodeStore, TrackerError


def _root() -> Path:
    return repo_root()


def _store() -> EpisodeStore:
    r = _root()
    return EpisodeStore(r / "stories/episode-history.json", r / "records/episode_log.json")


def _resolve(p: str) -> Path:
    path = Path(p)
    return path if path.is_absolute() else (Path.cwd() / path if path.exists() else _root() / path)


def _episode_paths(files: list[str], all_: bool) -> list[Path]:
    if all_ or not files:
        return config.episode_files()
    return [_resolve(f) for f in files]


def cmd_validate(args: argparse.Namespace) -> int:
    bible, locs, rules = config.load_character_bible(), config.load_locations(), config.load_rules()
    store = _store()
    history = store.episodes
    bad = 0
    for path in _episode_paths(args.files, args.all):
        ep = config.load_episode(path)
        rep = validate_episode(ep, bible, locs, rules)
        if args.novelty:
            for i in check_novelty(ep, history, rules).issues:
                rep.add(i.severity, i.code, i.message, i.where)
        print(rep.format())
        bad += 0 if rep.ok else 1
    return 1 if bad else 0


def cmd_render_script(args: argparse.Namespace) -> int:
    bible, locs, rules = config.load_character_bible(), config.load_locations(), config.load_rules()
    src = _resolve(args.file)
    ep = config.load_episode(src)
    out = Path(args.out) if args.out else src.with_suffix(".md")
    out.write_text(render_markdown(ep, bible, locs, rules["category_labels"]), encoding="utf-8")
    print(f"wrote {out}")
    if args.srt:
        srt = src.with_suffix(".srt") if args.srt is True else Path(args.srt)
        srt.write_text(to_srt(build_captions(ep)), encoding="utf-8")
        print(f"wrote {srt}")
    return 0


def cmd_storyboard(args: argparse.Namespace) -> int:
    bible, locs, rules = config.load_character_bible(), config.load_locations(), config.load_rules()
    src = _resolve(args.file)
    ep = config.load_episode(src)
    rep = validate_episode(ep, bible, locs, rules)
    if not rep.ok:
        print(rep.format())
        print("storyboard not generated: fix the script errors first")
        return 1
    sb = build_storyboard(ep, bible, locs, max_clip_seconds=args.max_clip, max_reference_slots=args.max_refs)
    out_dir = _root() / "episodes/storyboards"
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem
    save_json(out_dir / f"{stem}-storyboard.json", sb)
    (out_dir / f"{stem}-storyboard.md").write_text(render_storyboard_markdown(sb), encoding="utf-8")
    s = sb["summary"]
    print(f"{ep['episode_id']}: {s['shots']} shots in {s['clips']} clips; max {s['max_characters_in_one_shot']} characters in a shot; "
          f"{len(s['shots_over_reference_limit'])} shots over the {args.max_refs}-reference limit; "
          f"{len(s['missing_reference_images'])} reference images not created yet")
    store = _store()
    if store.exists(ep["episode_id"]) and store.get(ep["episode_id"])["production_status"] == "validated":
        store.set_status(ep["episode_id"], "storyboarded", note="storyboard generated")
    return 0


def cmd_register(args: argparse.Namespace) -> int:
    bible, locs, rules = config.load_character_bible(), config.load_locations(), config.load_rules()
    store = _store()
    rc = 0
    for path in _episode_paths(args.files, args.all):
        ep = config.load_episode(path)
        rep = validate_episode(ep, bible, locs, rules)
        for i in check_novelty(ep, store.episodes, rules).issues:
            rep.add(i.severity, i.code, i.message, i.where)
        print(rep.format())
        if not rep.ok:
            rc = 1
            continue
        if store.exists(ep["episode_id"]):
            print(f"  {ep['episode_id']} already registered; skipped")
            continue
        rel = str(path.resolve().relative_to(_root())) if path.resolve().is_relative_to(_root()) else str(path)
        store.register_episode(ep, rel)
        store.set_status(ep["episode_id"], "validated", note="passed story validator")
        print(f"  registered {ep['episode_id']} as 'validated'")
    return rc


def cmd_plan(args: argparse.Namespace) -> int:
    rules = config.load_rules()
    store = _store()
    seeds = load_json(_root() / "stories/story-ideas.json")["ideas"]
    slots = plan_next_slots(store.episodes, rules, args.n, seeds)
    for s in slots:
        print(f"#{s['episode_number']:03d} day {((s['slot_no'] - 1) // 3) + 1}: {s['category']:<24} "
              f"loc={s['suggested_location']:<17} lead={s['suggested_lead']:<7} topic={s['suggested_topic']} seed={s['seed_idea_id']}")
    if args.write:
        out = _root() / "stories/weekly-content-plan.json"
        save_json(out, {
            "description": "Planned slots generated by `python -m poppyville plan`. Slots are constraints for the writer, not scripts. "
                           "Volume per day depends on the animation quality test; 3/day is the long-term goal, not the starting rate.",
            "basis_episodes_in_history": len(store.episodes), "slots": slots})
        print(f"wrote {out}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    store = _store()
    print(json.dumps(store.summary(), indent=2))
    for e in sorted(store.episodes, key=lambda e: e["number"]):
        print(f"{e['episode_id']} {e['title']:<34} {e['production_status']:<14} publish={e['publishing_status']:<12} video={'yes' if e['video_file'] else 'none'}")
    return 0


def cmd_estimate(args: argparse.Namespace) -> int:
    bible, locs = config.load_character_bible(), config.load_locations()
    pricing = load_json(_root() / "config/pricing.json")
    ep = config.load_episode(_resolve(args.file))
    sb = build_storyboard(ep, bible, locs)
    if args.model:
        print(json.dumps(estimate_episode_cost(sb, args.model, pricing, args.attempts), indent=2))
    else:
        print(f"{ep['episode_id']} estimated total USD per episode (attempts per kept second = 2 / 3 / 5):")
        for row in scenarios(sb, pricing):
            print(f"  {row['model']:<30} {row['x2']:>7.2f} {row['x3']:>7.2f} {row['x5']:>7.2f}")
        print(f"Prices as of {pricing['as_of']}; estimates only. No spend has occurred.")
    return 0


def cmd_check_publish(args: argparse.Namespace) -> int:
    store = _store()
    controls = load_controls(_root() / "records/publishing_controls.json")
    rec = store.get(args.episode_id) if store.exists(args.episode_id) else None
    print(check_publishable(rec, controls, _root() / "review").format())
    return 0


def cmd_init_review(args: argparse.Namespace) -> int:
    bible, locs, rules = config.load_character_bible(), config.load_locations(), config.load_rules()
    store = _store()
    rec = store.get(args.episode_id)
    ep = config.load_episode(_root() / rec["script_file"])
    pkg = init_review_package(ep, bible, locs, rules["category_labels"], _root() / "review")
    ok, missing = package_status(args.episode_id, _root() / "review", "pending")
    print(f"review package at {pkg}; complete={ok}; still missing: {', '.join(missing) or 'nothing'}")
    return 0


def cmd_approve(args: argparse.Namespace) -> int:
    """OWNER approval only. Never run this unless the owner has just approved this episode in chat."""
    store = _store()
    try:
        store.approve(args.episode_id, args.approved_by, args.evidence)
    except TrackerError as exc:
        print(f"cannot approve: {exc}")
        return 1
    print(f"{args.episode_id} approved by {args.approved_by}")
    return 0


def cmd_render_bible(args: argparse.Namespace) -> int:
    from .bible_docs import render_character_bible_md, render_neighbourhood_md
    for name, text in (("character-bible.md", render_character_bible_md(config.load_character_bible())),
                       ("neighbourhood.md", render_neighbourhood_md(config.load_locations()))):
        out = _root() / "bible" / name
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out}")
    return 0


def cmd_animatic(args: argparse.Namespace) -> int:
    from .editing.animatic import AnimaticError, probe_duration, render_animatic
    src = _resolve(args.file)
    ep = config.load_episode(src)
    rep = validate_episode(ep, config.load_character_bible(), config.load_locations(), config.load_rules())
    if not rep.ok:
        print(rep.format())
        print("animatic not rendered: fix the script errors first")
        return 1
    out = Path(args.out) if args.out else _root() / "assets/video/animatics" / f"{src.stem}-animatic.mp4"
    try:
        render_animatic(ep, config.load_character_bible(), out, font=args.font)
    except AnimaticError as exc:
        print(f"error: {exc}")
        return 1
    dur = probe_duration(out)
    print(f"wrote {out} ({dur:.1f} s; script says {ep['duration_seconds']} s). "
          "This is a timing draft stamped 'ANIMATIC - NOT FINAL'; it can never be recorded as the episode video.")
    return 0


def cmd_title_check(args: argparse.Namespace) -> int:
    from .packaging import check_title
    names = [c["name"] for c in config.load_character_bible()["characters"].values()]
    title = args.title
    if args.episode:
        title = title or config.load_episode(_resolve(args.episode))["title"]
    if not title:
        print("give a title or --episode")
        return 2
    rep = check_title(title, args.thumb or "", names)
    print(f'"{title}"' + (f'  /  thumbnail: "{args.thumb}"' if args.thumb else ""))
    print(rep.format())
    return 0 if rep.ok else 1


def cmd_style_prompts(args: argparse.Namespace) -> int:
    from .packaging import build_style_sheet
    out = _root() / "docs/style-exploration" / f"{args.character}-styles.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_style_sheet(config.load_character_bible(), args.character), encoding="utf-8")
    print(f"wrote {out}")
    return 0


def _video_format(args: argparse.Namespace):
    from .editing.ffmpeg_tools import VideoFormat
    return VideoFormat(args.width, args.height, args.fps)



def cmd_init_assembly(args: argparse.Namespace) -> int:
    from .editing.assemble import init_assembly_manifest
    bible, locs = config.load_character_bible(), config.load_locations()
    src = _resolve(args.file)
    ep = config.load_episode(src)
    sb = build_storyboard(ep, bible, locs, max_clip_seconds=args.max_clip)
    rel = src.resolve().relative_to(_root()).as_posix() if src.resolve().is_relative_to(_root()) else str(src)
    manifest = init_assembly_manifest(ep, sb, rel)
    out = Path(args.out) if args.out else _root() / "episodes/assembly" / f"{src.stem}-assembly.json"
    if out.exists() and not args.force:
        print(f"{out} already exists; use --force to overwrite it")
        return 1
    save_json(out, manifest)
    print(f"wrote {out}: {len(manifest['clips'])} clips and {len(manifest['voice'])} voice lines expected under "
          f"media/{ep['episode_id']}/")
    return 0


def cmd_prompt_pack(args: argparse.Namespace) -> int:
    from .editing.assemble import init_assembly_manifest
    from .storyboard.prompt_pack import render_prompt_pack
    bible, locs = config.load_character_bible(), config.load_locations()
    src = _resolve(args.file)
    ep = config.load_episode(src)
    sb = build_storyboard(ep, bible, locs, max_clip_seconds=args.max_clip)
    rel = src.resolve().relative_to(_root()).as_posix() if src.resolve().is_relative_to(_root()) else str(src)
    manifest = init_assembly_manifest(ep, sb, rel)
    man_path = _root() / "episodes/assembly" / f"{src.stem}-assembly.json"
    if man_path.exists() and not args.force:
        existing = load_json(man_path)
        if [c["clip_id"] for c in existing["clips"]] != [c["clip_id"] for c in manifest["clips"]] or \
                [c["shot_ids"] for c in existing["clips"]] != [c["shot_ids"] for c in manifest["clips"]]:
            print(f"{man_path} exists with a different clip layout; use --force to replace it "
                  f"(or the same --max-clip it was made with)")
            return 1
        manifest = existing
    else:
        save_json(man_path, manifest)
        print(f"wrote {man_path}")
    out = Path(args.out) if args.out else _root() / "episodes/prompt-packs" / f"{src.stem}-prompts.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_prompt_pack(ep, sb, bible, manifest), encoding="utf-8")
    (_root() / "media" / ep["episode_id"] / "clips").mkdir(parents=True, exist_ok=True)
    (_root() / "media" / ep["episode_id"] / "voice").mkdir(parents=True, exist_ok=True)
    print(f"wrote {out}: {len(sb['clips'])} clip prompts; save clips in media/{ep['episode_id']}/clips/")
    return 0


def cmd_assemble(args: argparse.Namespace) -> int:
    from .editing.assemble import AssemblyError, assemble
    from .editing.ffmpeg_tools import FFmpegError
    man_path = _resolve(args.manifest)
    manifest = load_json(man_path)
    ep = config.load_episode(_resolve(manifest["script"]))
    try:
        res = assemble(manifest, _root(), ep, config.load_character_bible(), _video_format(args),
                       allow_placeholders=args.allow_placeholders, keep_work=args.keep_work,
                       burn_captions=args.burn_captions)
    except (AssemblyError, FFmpegError) as exc:
        print(f"assembly failed: {exc}")
        return 1
    print(f"wrote {res['output']} ({res['duration']} s, {res['voice_lines']} voice lines, {res['sfx']} sfx, "
          f"music={'yes' if res['music'] else 'no'})")
    print(f"wrote {res['captions']} and thumbnail {res['thumbnail']} (at {res['thumbnail_time']} s)")
    if res["draft"]:
        print(f"DRAFT: placeholder cards for clips {', '.join(res['placeholder_clips']) or 'none'}; "
              f"{len(res['skipped_audio'])} audio file(s) missing. A draft never passes video QC.")
    if res["draft"]:
        return 0
    from .production.qc import MediaError, media_qc
    try:
        qc = media_qc(Path(res["output"]), ep, fps=args.fps, srt=Path(res["captions"]))
    except MediaError as exc:
        print(f"QC could not run: {exc}")
        return 1
    Path(str(res["output"]) + ".qc.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    for c in qc["checks"]:
        print(f"  {'ok ' if c['ok'] else 'NO '} {c['check']}: {c['detail']}")
    print("QC passed (technical only; the owner still reviews and approves)" if qc["passed"] else "QC FAILED")
    return 0 if qc["passed"] else 1



def cmd_produce(args: argparse.Namespace) -> int:
    from .production import BLOCKED, produce
    res = produce(_resolve(args.file), _root(), tech_test=args.tech_test, burn_captions=args.burn_captions)
    print(f"{res['episode_id']}: {res['status']}" + (f" - {res.get('reason')}" if res.get("reason") else ""))
    for st in res["stages"]:
        print(f"  {'ok ' if st['ok'] else 'NO '} {st['stage']}")
    if res.get("final_mp4"):
        print(f"  file: {res['final_mp4']}")
    if res.get("captioned_mp4"):
        print(f"  captioned copy (Instagram): {res['captioned_mp4']}")
    print(f"  report: {res['work_dir']}/run-report.json  (nothing was approved, uploaded or published)")
    return 1 if res["status"] == BLOCKED else 0


def cmd_controls(args: argparse.Namespace) -> int:
    print(json.dumps(load_controls(_root() / "records/publishing_controls.json"), indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="poppyville", description="Poppyville Studio tools (no spending, no uploads)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("validate", help="validate episode script JSON files")
    s.add_argument("files", nargs="*")
    s.add_argument("--all", action="store_true")
    s.add_argument("--novelty", action="store_true", help="also check repetition against the episode history")
    s.set_defaults(fn=cmd_validate)

    s = sub.add_parser("render-script", help="render a script JSON to Markdown (and optional SRT)")
    s.add_argument("file")
    s.add_argument("--out")
    s.add_argument("--srt", nargs="?", const=True, default=None)
    s.set_defaults(fn=cmd_render_script)

    s = sub.add_parser("storyboard", help="generate storyboard JSON + Markdown")
    s.add_argument("file")
    s.add_argument("--max-clip", type=float, default=8.0)
    s.add_argument("--max-refs", type=int, default=3)
    s.set_defaults(fn=cmd_storyboard)

    s = sub.add_parser("register", help="validate and register episodes in the story database")
    s.add_argument("files", nargs="*")
    s.add_argument("--all", action="store_true")
    s.set_defaults(fn=cmd_register)

    s = sub.add_parser("plan", help="plan upcoming episode slots against the content allocation")
    s.add_argument("--n", type=int, default=21)
    s.add_argument("--write", action="store_true")
    s.set_defaults(fn=cmd_plan)

    sub.add_parser("status", help="show episode tracker status").set_defaults(fn=cmd_status)

    s = sub.add_parser("estimate-cost", help="estimate generation cost for an episode")
    s.add_argument("file")
    s.add_argument("--model")
    s.add_argument("--attempts", type=float)
    s.set_defaults(fn=cmd_estimate)

    s = sub.add_parser("check-publish", help="ask the publishing gate whether an episode may be queued")
    s.add_argument("episode_id")
    s.set_defaults(fn=cmd_check_publish)

    s = sub.add_parser("init-review", help="create the review package skeleton for an episode")
    s.add_argument("episode_id")
    s.set_defaults(fn=cmd_init_review)

    s = sub.add_parser("approve", help="OWNER approval only (see CLAUDE.md)")
    s.add_argument("episode_id")
    s.add_argument("--approved-by", required=True)
    s.add_argument("--evidence", required=True, help="the owner's approval message")
    s.set_defaults(fn=cmd_approve)

    s = sub.add_parser("animatic", help="render a free, timed storyboard video (draft, never the final episode)")
    s.add_argument("file")
    s.add_argument("--out")
    s.add_argument("--font", help="path to a .ttf font if the default is not found")
    s.set_defaults(fn=cmd_animatic)

    s = sub.add_parser("title-check", help="check a title and thumbnail text against kid-safe packaging rules")
    s.add_argument("title", nargs="?")
    s.add_argument("--thumb", default="")
    s.add_argument("--episode", help="use this episode's title")
    s.set_defaults(fn=cmd_title_check)

    s = sub.add_parser("style-prompts", help="write an art-style exploration prompt sheet for one character")
    s.add_argument("--character", default="sophie")
    s.set_defaults(fn=cmd_style_prompts)

    s = sub.add_parser("produce", help="local production run: voices, music, animation, final MP4 and QC (never uploads)")
    s.add_argument("file")
    s.add_argument("--tech-test", action="store_true",
                   help="allow placeholder art and missing voices to prove the pipeline; output is never an episode")
    s.add_argument("--burn-captions", action="store_true",
                   help="also write a copy with captions drawn into the picture, for Instagram Reels")
    s.set_defaults(fn=cmd_produce)

    s = sub.add_parser("init-assembly", help="write an assembly manifest listing the media files a script needs")
    s.add_argument("file")
    s.add_argument("--out")
    s.add_argument("--max-clip", type=float, default=8.0)
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_init_assembly)

    s = sub.add_parser("prompt-pack", help="prompts to paste into an AI video website by hand, plus the matching assembly manifest")
    s.add_argument("file")
    s.add_argument("--out")
    s.add_argument("--max-clip", type=float, default=0.0,
                   help="seconds per clip; 0 (default) = one clip per shot, best for tools without multi-shot")
    s.add_argument("--force", action="store_true", help="replace an existing assembly manifest")
    s.set_defaults(fn=cmd_prompt_pack)

    s = sub.add_parser("assemble", help="assemble clips, voices, sfx and music into the finished video (needs ffmpeg)")
    s.add_argument("manifest")
    s.add_argument("--allow-placeholders", action="store_true",
                   help="fill missing clips with placeholder cards and skip missing audio; output is a DRAFT")
    s.add_argument("--burn-captions", action="store_true",
                   help="draw the captions into the picture (for Instagram Reels); writes *-captioned.mp4")
    s.add_argument("--keep-work", action="store_true")
    s.add_argument("--width", type=int, default=1080)
    s.add_argument("--height", type=int, default=1920)
    s.add_argument("--fps", type=int, default=24)
    s.set_defaults(fn=cmd_assemble)


    sub.add_parser("render-bible", help="render bible/character-bible.md from the JSON").set_defaults(fn=cmd_render_bible)
    sub.add_parser("controls", help="show publishing controls").set_defaults(fn=cmd_controls)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except TrackerError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
