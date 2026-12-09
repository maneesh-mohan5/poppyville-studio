#!/usr/bin/env python3
"""Poppyville setup checker (true stories, science and quizzes). Run from the project folder:  python scripts/doctor.py

Checks this computer for everything the free pipeline needs and says what to fix, in plain words.
It only reads; it installs nothing and changes nothing.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIN = sys.platform.startswith("win")
MAC = sys.platform == "darwin"


def run(cmd: list[str], timeout: int = 60) -> tuple[int, str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=ROOT)
        return r.returncode, (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s"
    except OSError as exc:
        return 1, str(exc)


def install_hint(tool: str) -> str:
    hints = {
        "ffmpeg": ("winget install Gyan.FFmpeg", "brew install ffmpeg", "sudo apt install ffmpeg"),
        "node": ("winget install OpenJS.NodeJS.LTS", "brew install node", "install Node 22+ from nodejs.org"),
        "git": ("winget install Git.Git", "brew install git", "sudo apt install git"),
        "claude": ("see Anthropic's official Claude Code install page",) * 3,
    }
    w, m, l = hints[tool]
    return w if WIN else m if MAC else l


def main() -> int:
    results: list[tuple[str, bool, str, bool]] = []  # (check, ok, detail/fix, required)

    def add(name: str, ok: bool, detail: str, required: bool = True) -> None:
        results.append((name, ok, detail, required))

    v = sys.version_info
    add("Python 3.10 or newer", v >= (3, 10), f"found {v.major}.{v.minor}" if v >= (3, 10) else
        f"found {v.major}.{v.minor}; install Python 3.12")

    inside = (ROOT / "bible" / "character-bible.json").is_file() and (ROOT / "src" / "poppyville").is_dir()
    add("Project folder complete", inside, "ok" if inside else "run this from the poppyville-studio folder")

    installed = importlib.util.find_spec("poppyville") is not None
    add("Project commands installed", installed, "ok" if installed else
        'run:  python -m pip install -e ".[test]"   (inside the project folder)')

    has_pytest = importlib.util.find_spec("pytest") is not None
    add("pytest (tests)", has_pytest, "ok" if has_pytest else 'run:  python -m pip install -e ".[test]"')

    for tool, required in (("git", True), ("ffmpeg", True), ("node", False), ("claude", False)):
        exe = shutil.which(tool)
        detail = "ok"
        ok = exe is not None
        if ok and tool == "node":
            _, out = run(["node", "--version"])
            m = re.match(r"v(\d+)\.(\d+)", out)
            ok = bool(m) and (int(m.group(1)), int(m.group(2))) >= (22, 19)
            detail = f"{out} (HyperFrames needs 22.19+)" if not ok else out
        elif ok and tool == "ffmpeg":
            detail = run(["ffmpeg", "-version"])[1].splitlines()[0][:60]
        elif not ok:
            detail = f"not found; install: {install_hint(tool)}"
        label = {"node": "Node.js 22.19+ (HyperFrames, optional)", "claude": "Claude Code (optional here)"}.get(tool, tool)
        add(label, ok, detail, required)

    kok = importlib.util.find_spec("kokoro") is not None and importlib.util.find_spec("soundfile") is not None
    add("Kokoro voices (free, local)", kok, "ok (model downloads on first use)" if kok else
        'run:  python -m pip install "kokoro>=0.9.4" soundfile', False)
    esp = shutil.which("espeak-ng") or any(Path(p).is_file() for p in (
        r"C:\Program Files\eSpeak NG\espeak-ng.exe", r"C:\Program Files (x86)\eSpeak NG\espeak-ng.exe"))
    add("espeak-ng (helps Kokoro with unusual words)", bool(esp), "ok" if esp else
        f"install: {'winget install eSpeak-NG.eSpeak-NG' if WIN else 'brew install espeak-ng' if MAC else 'sudo apt install espeak-ng'}", False)
    hf = any((Path.home() / d / "hyperframes" / "SKILL.md").is_file() for d in (".agents/skills", ".claude/skills"))
    add("HyperFrames skills (free local animation)", hf, "ok" if hf else "run:  npx skills add heygen-com/hyperframes", False)
    paid = ROOT / "config" / "paid-services.json"
    if paid.is_file():
        p = json.loads(paid.read_text(encoding="utf-8"))
        safe = not p.get("allow_paid_plans") and not p.get("heygen_cloud_render") and \
            not p.get("elevenlabs", {}).get("commercial_licence_confirmed")
        add("Spending switches all OFF", safe, "ok ($0 mode)" if safe else "a paid switch is ON in config/paid-services.json")
    man = ROOT / "assets" / "audio" / "foley" / "manifest.json"
    n = len(json.loads(man.read_text(encoding="utf-8")).get("sounds", [])) if man.is_file() else 0
    add("Foley sounds (crowd, footsteps, rain)", n > 0, f"{n} in library" if n else
        "none yet: see assets/audio/foley/README.md", False)

    if shutil.which("git"):
        code, out = run(["git", "remote", "get-url", "origin"])
        ok = code == 0 and "poppyville-studio" in out
        add("GitHub remote", ok, out if ok else "no 'origin' remote; clone from GitHub (docs/setup-claude-code.md)", False)

    controls = ROOT / "records" / "publishing_controls.json"
    if controls.is_file():
        c = json.loads(controls.read_text(encoding="utf-8"))
        ok = c.get("master_pause") is True and c.get("automated_publishing_enabled") is False
        add("Publishing safety (pause ON, automation OFF)", ok, "ok" if ok else "publishing controls changed; check with the owner")

    env = ROOT / ".env"
    if env.exists():
        code, out = run(["git", "check-ignore", ".env"])
        add(".env kept out of git", code == 0, "ok" if code == 0 else ".env is NOT ignored; do not commit it")

    if installed and has_pytest and not os.environ.get("POPPYVILLE_DOCTOR_SKIP_TESTS"):
        print("Running the test suite (about 1-2 minutes)...", flush=True)
        code, out = run([sys.executable, "-m", "pytest", "-o", "addopts=", "-q"], timeout=900)
        summary = [l for l in out.splitlines() if re.search(r"\d+ (passed|failed|error)", l)]
        last = summary[-1].strip("= ") if summary else (out if code == 124 else "")
        add("Test suite", code == 0, last or ("passed" if code == 0 else "failed"))

    width = max(len(r[0]) for r in results)
    print("Poppyville setup check\n")
    for name, ok, detail, required in results:
        mark = "OK  " if ok else ("FIX " if required else "--  ")
        print(f"  {mark} {name.ljust(width)}  {detail}")
    missing = [r for r in results if not r[1] and r[3]]
    print()
    if missing:
        print(f"{len(missing)} required item(s) to fix. Fix them, then run this again.")
        return 1
    print("All required items are ready. Optional items marked -- can wait.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
