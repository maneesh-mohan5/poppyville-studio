# Setting up Poppyville in Claude Code (free, step by step)

Use **Claude Code on your computer** for building and production, and the **Claude app** for decisions and review.
Everything below is free apart from your existing Claude Pro plan.

## 1. Folder and files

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
pip install pytest
python -m pytest
python -m poppyville animatic episodes/episode-003-five-apples.json
```
(On Mac use `pip3` / `python3`.) Expect about 136 passing tests and an animatic MP4 in `assets/video/animatics/`.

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
Create an **empty private** repository on github.com named `poppyville-studio`, then:
```
git remote add origin https://github.com/YOUR-NAME/poppyville-studio.git
git push -u origin main
```
Sign in through the browser window. Never paste a password or token into Claude Code. After the push, the
`checks` workflow runs the tests on GitHub automatically.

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
