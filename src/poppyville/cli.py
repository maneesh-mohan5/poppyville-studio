"""Command-line interface:  python -m poppyville <command> ...

Nothing here spends money, calls a paid API, or uploads anything.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config
from .editing import build_captions, to_srt
from .io_utils import load_json, save_json
from .paths import repo_root
from .publishing import (check_publishable, init_review_package, load_controls, package_status)
from .quality_control import validate_episode
from .script_writer import render_markdown
from .story_generator import check_novelty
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


def cmd_status(args: argparse.Namespace) -> int:
    store = _store()
    print(json.dumps(store.summary(), indent=2))
    for e in sorted(store.episodes, key=lambda e: e["number"]):
        print(f"{e['episode_id']} {e['title']:<34} {e['production_status']:<14} publish={e['publishing_status']:<12} video={'yes' if e['video_file'] else 'none'}")
    return 0


def cmd_topics(args: argparse.Namespace) -> int:
    from .story_generator.topics import free_topics
    bank = load_json(_root() / "stories/topic-bank.json")["topics"]
    picks = free_topics(bank, _store().episodes, config.load_rules(), args.n)
    for t in picks:
        print(f"{t['id']}  {t['category']:<18} {t['structure']:<22} {t['topic']}")
    if not picks:
        print("no free topics: add more to stories/topic-bank.json")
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
    title = args.title
    if args.episode:
        title = title or config.load_episode(_resolve(args.episode))["title"]
    if not title:
        print("give a title or --episode")
        return 2
    rep = check_title(title, args.thumb or "")
    print(f'"{title}"' + (f'  /  thumbnail: "{args.thumb}"' if args.thumb else ""))
    print(rep.format())
    return 0 if rep.ok else 1


def cmd_produce(args: argparse.Namespace) -> int:
    from .production import BLOCKED, produce
    res = produce(_resolve(args.file), _root(), tech_test=args.tech_test)
    print(f"{res['episode_id']}: {res['status']}" + (f" - {res.get('reason')}" if res.get("reason") else ""))
    for st in res["stages"]:
        print(f"  {'ok ' if st['ok'] else 'NO '} {st['stage']}")
    if res.get("final_mp4"):
        print(f"  file: {res['final_mp4']}")
    print(f"  report: {res['work_dir']}/run-report.json  (nothing was approved, uploaded or published)")
    return 1 if res["status"] == BLOCKED else 0


def _load_env() -> None:
    """Read KEY=VALUE lines from .env (git-ignored) into the environment, without printing them."""
    import os
    env = _root() / ".env"
    if env.is_file():
        for line in env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


def cmd_spend_check(args: argparse.Namespace) -> int:
    from .production.spend_guard import check_elevenlabs, elevenlabs_fetch, load_policy, log_decision
    _load_env()
    res = check_elevenlabs(load_policy(_root()), args.purpose, args.chars, elevenlabs_fetch)
    log_decision(_root(), res)
    print(f"ElevenLabs for {args.purpose}: {'ALLOWED' if res.allowed else 'BLOCKED'}"
          + (f" (credits left: {res.credits_left})" if res.credits_left is not None else ""))
    for r in res.reasons:
        print(f"  - {r}")
    return 0 if res.allowed else 1


def cmd_voice_audition(args: argparse.Namespace) -> int:
    from .production.voices import VoiceUnavailable, audition
    from .production.spend_guard import SpendBlocked
    _load_env()
    lines = args.line or ["In 1931, a young draughtsman drew a map nobody asked for.", "Here is why it changed every city you have ever visited."]
    out = _root() / "assets" / "audio" / "auditions"
    try:
        files = audition(_root(), args.character, lines, out, engine=args.engine)
    except (VoiceUnavailable, SpendBlocked) as exc:
        print(f"not made: {exc}")
        return 1
    for f in files:
        print(f"wrote {f}")
    print("Listen and tell Claude which voice to keep. Audition files are never used in a video.")
    return 0


def cmd_foley_add(args: argparse.Namespace) -> int:
    from .production.foley import FoleyError, add_sound
    try:
        e = add_sound(_root(), Path(args.file), args.tags.split(","), args.licence, args.source, args.author)
    except FoleyError as exc:
        print(f"not added: {exc}")
        return 1
    print(f"added {e['file']} tags={','.join(e['tags'])} licence={e['licence']}")
    return 0


def cmd_foley_check(args: argparse.Namespace) -> int:
    from .production.foley import needed
    res = needed(_root(), [config.load_episode(p) for p in config.episode_files()])
    print(f"covered by the library: {len(res['covered'])}; still needed: {len(res['missing'])}")
    for name, shots in sorted(res["missing"].items()):
        print(f"  needed: {name}  ({', '.join(shots)})")
    return 0


def cmd_controls(args: argparse.Namespace) -> int:
    print(json.dumps(load_controls(_root() / "records/publishing_controls.json"), indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="poppyville", description="Poppyville Studio tools: true stories, science and quizzes (no spending, no uploads)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("validate", help="validate story script JSON files")
    s.add_argument("files", nargs="*")
    s.add_argument("--all", action="store_true")
    s.add_argument("--novelty", action="store_true", help="also check repetition against the episode history")
    s.set_defaults(fn=cmd_validate)

    s = sub.add_parser("render-script", help="render a script JSON to Markdown (and optional SRT)")
    s.add_argument("file")
    s.add_argument("--out")
    s.add_argument("--srt", nargs="?", const=True, default=None)
    s.set_defaults(fn=cmd_render_script)

    s = sub.add_parser("register", help="validate and register episodes in the story database")
    s.add_argument("files", nargs="*")
    s.add_argument("--all", action="store_true")
    s.set_defaults(fn=cmd_register)

    sub.add_parser("status", help="show episode tracker status").set_defaults(fn=cmd_status)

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

    s = sub.add_parser("title-check", help="check a title and thumbnail text against the honest-title rules")
    s.add_argument("title", nargs="?")
    s.add_argument("--thumb", default="")
    s.add_argument("--episode", help="use this episode's title")
    s.set_defaults(fn=cmd_title_check)

    s = sub.add_parser("produce", help="local production run: voices, music, animation, final MP4 and QC (never uploads)")
    s.add_argument("file")
    s.add_argument("--tech-test", action="store_true",
                   help="allow placeholder art and missing voices to prove the pipeline; output is never an episode")
    s.set_defaults(fn=cmd_produce)

    s = sub.add_parser("spend-check", help="check that ElevenLabs is still free to use for a purpose (read-only)")
    s.add_argument("--purpose", default="audition", choices=["audition", "publish"])
    s.add_argument("--chars", type=int, default=500)
    s.set_defaults(fn=cmd_spend_check)

    s = sub.add_parser("voice-audition", help="make sample lines for one character's voice so the owner can listen")
    s.add_argument("character")
    s.add_argument("--engine", default="kokoro", choices=["kokoro", "elevenlabs"])
    s.add_argument("--line", action="append", help="a line to speak (repeatable)")
    s.set_defaults(fn=cmd_voice_audition)

    s = sub.add_parser("foley-add", help="add a CC0 or owner-recorded sound to the foley library")
    s.add_argument("file")
    s.add_argument("--tags", required=True, help="comma-separated, e.g. woof,bark")
    s.add_argument("--licence", required=True, choices=["CC0", "owner-recorded"])
    s.add_argument("--source", required=True, help="page URL for CC0, or 'recorded by owner'")
    s.add_argument("--author", default="")
    s.set_defaults(fn=cmd_foley_add)

    sub.add_parser("foley-check", help="list the real-world sounds the scripts still need").set_defaults(fn=cmd_foley_check)

    s = sub.add_parser("topics", help="list topic-bank ideas that are free to use next (cool-downs applied)")
    s.add_argument("--n", type=int, default=10)
    s.set_defaults(fn=cmd_topics)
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
