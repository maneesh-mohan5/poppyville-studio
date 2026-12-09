# Poppyville (true stories, science and quizzes) one-command setup for Windows (free tools only; nothing is bought, no account is created).
# Run in PowerShell from the project folder:
#     powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1
# Safe to run again: anything already installed is skipped.
$ErrorActionPreference = "Continue"
Set-Location (Join-Path $PSScriptRoot "..")

function Step($t) { Write-Host "`n== $t" -ForegroundColor Cyan }
function Have($cmd) { return [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function WingetInstall($id, $cmd) {
    if ($cmd -and (Have $cmd)) { Write-Host "  already installed: $id"; return }
    winget install --id $id -e --accept-source-agreements --accept-package-agreements --silent
}

Step "1/7 Free programs (Python, Node.js, Git, ffmpeg, espeak-ng, Inkscape)"
if (-not (Have "winget")) { Write-Host "  winget is missing: install 'App Installer' from the Microsoft Store, then run this again." -ForegroundColor Yellow; exit 1 }
WingetInstall "Python.Python.3.12" "python"
WingetInstall "OpenJS.NodeJS.LTS" "node"
WingetInstall "Git.Git" "git"
WingetInstall "Gyan.FFmpeg" "ffmpeg"
WingetInstall "eSpeak-NG.eSpeak-NG" "espeak-ng"
WingetInstall "Inkscape.Inkscape" "inkscape"
# pick up newly installed programs without reopening the window
$env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")

Step "2/7 Project commands and tests"
python -m pip install --upgrade pip
python -m pip install -e ".[test]"

Step "3/7 Kokoro voices (free; the voice model downloads once on first use)"
python -m pip install "kokoro>=0.9.4" soundfile

Step "4/7 HyperFrames animation skills (free, local rendering)"
$nodeVer = (node --version) 2>$null
Write-Host "  Node $nodeVer (HyperFrames needs 22.19 or newer)"
npx --yes skills add heygen-com/hyperframes

Step "5/7 Reviewed third-party helpers (pinned versions)"
powershell -ExecutionPolicy Bypass -File scripts\install-third-party.ps1

Step "6/7 Secrets file (stays on this laptop, never in git)"
if (-not (Test-Path ".env")) { Copy-Item ".env.example" ".env"; Write-Host "  created .env from .env.example (keys stay empty unless you add them)" }
else { Write-Host "  .env already exists" }

Step "7/7 Setup check"
python scripts\doctor.py
Write-Host "`nNext: open Claude Code in this folder (type: claude) and run /pv-session." -ForegroundColor Green
Write-Host "Optional voice test:  python -m poppyville voice-audition narrator"
