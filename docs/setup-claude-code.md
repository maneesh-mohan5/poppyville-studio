# Setting up Poppyville in Claude Code (free, step by step)

Use **Claude Code on your computer** for building and production, and the **Claude app** for decisions and review.
Everything below is free apart from your existing Claude Pro plan.

## 1. Folder and files

Easiest: clone from GitHub (step 6) instead of using the zip.

Windows (PowerShell):
```
mkdir $HOME\Projects
Move-Item $HOME\Downloads\poppyville-studio.zip $HOME\Projects\
cd $HOME\Projects
Expand-Archive poppyville-studio.zip .
cd poppyville-studio
```
Mac (Terminal):
```
mkdir -p ~/Projects && mv ~/Downloads/poppyville-studio.zip ~/Projects/ && cd ~/Projects
unzip poppyville-studio.zip && cd poppyville-studio
```

## Fastest way: one command (Windows)

After cloning (step 6) or unzipping, in PowerShell inside the project folder:
```
powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1
```
It installs Python, Node.js, Git, ffmpeg, espeak-ng and Inkscape (free, via winget), the project commands, Kokoro
voices, the HyperFrames skills and the pinned helpers, creates `.env`, then runs the setup check. Mac:
`bash scripts/setup-mac.sh`. Safe to run again. Steps 2-4 below are the same thing done by hand.

## 2. Free tools (once)

Windows:
```
winget install Python.Python.3.12
winget install OpenJS.NodeJS.LTS
winget install Git.Git
winget install Gyan.FFmpeg
```
Mac (needs Homebrew from brew.sh): `brew install python node git ffmpeg`

Close and reopen the terminal, then `cd` back into the folder. HyperFrames needs Node 22.19 or newer (`node --version`).

## 3. Check the project works
```
python -m pip install -e ".[test]"
python scripts/doctor.py
python -m pytest -q
python -m poppyville animatic episodes/episode-003-five-apples.json
```
(On Mac use `python3`.) The first line installs the project's commands (do it once, inside the project folder).
`doctor.py` checks every tool and tells you exactly what to fix. Expect all tests to pass and an animatic MP4 in
`assets/video/animatics/`.

## 4. Third-party tools (optional, pinned)
```
bash scripts/install-third-party.sh        # Mac/Linux
powershell -File scripts/install-third-party.ps1   # Windows
npx skills add heygen-com/hyperframes      # free local animation skills
```

## 5. Claude Code
Install it from Anthropic's official Claude Code page, then in the project folder:
```
claude
```
Log in with your **Claude Pro account** (not an API key, so nothing is billed). Then, inside Claude Code:
```
/plugin install claude-code-setup@claude-plugins-official
/plugin install claude-md-management@claude-plugins-official
```
Claude Code asks before running commands it is not pre-allowed to run (see `.claude/settings.json`). Read each request.
Recording an approval, registering an episode, committing and pushing always ask you first.

## 6. GitHub (free, private)
The project already lives in your private repository `maneesh-mohan5/poppyville-studio`. On a new computer,
get it with (instead of the zip in step 1):
```
git clone https://github.com/maneesh-mohan5/poppyville-studio.git
cd poppyville-studio
```
Sign in through the browser window if asked. Never paste a password or token into Claude Code. Every push runs the
`Poppyville tests` workflow on GitHub automatically.

## 7. Daily use (type these in Claude Code)

| You type | What happens |
|---|---|
| `/pv-session` | Short status, the one next step |
| `/pv-plan-week` | Next episodes planned against the content mix |
| `/pv-episode` | One new script: validated, storyboarded, animatic rendered, title checked; you approve |
| `/pv-animatic` | A timing preview video of any script |
| `/pv-style-test` | Prompts to try one character in several styles; you choose the look |
| `/pv-review-package` | Everything for your final review; you say yes or no |

Work in short sessions; Pro limits reset over a few hours.
