#!/usr/bin/env bash
# Poppyville (true stories, science and quizzes) one-command setup for macOS (free tools only). Run from the project folder: bash scripts/setup-mac.sh
set -u
cd "$(dirname "$0")/.."
command -v brew >/dev/null || { echo "Install Homebrew first: https://brew.sh"; exit 1; }
echo "== 1/7 Free programs"; brew install python node git ffmpeg espeak-ng; brew install --cask inkscape || true
echo "== 2/7 Project commands"; python3 -m pip install -e ".[test]"
echo "== 3/7 Kokoro voices"; python3 -m pip install "kokoro>=0.9.4" soundfile
echo "== 4/7 HyperFrames skills"; npx --yes skills add heygen-com/hyperframes
echo "== 5/7 Third-party helpers"; bash scripts/install-third-party.sh
echo "== 6/7 Secrets file"; [ -f .env ] || cp .env.example .env
echo "== 7/7 Setup check"; python3 scripts/doctor.py
echo "Next: run 'claude' in this folder and type /pv-session."
