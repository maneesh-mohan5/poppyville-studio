# Clone the vetted third-party tools into .\third_party at the reviewed commit. Nothing is installed globally.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
New-Item -ItemType Directory -Force -Path third_party | Out-Null
Get-Content scripts/third-party.lock | Where-Object { $_ -and -not $_.StartsWith("#") } | ForEach-Object {
  $name, $url, $commit, $licence, $why = $_.Split("|")
  $dir = "third_party/$name"
  if (-not (Test-Path "$dir/.git")) { git clone --quiet $url $dir }
  git -C $dir fetch --quiet origin $commit
  git -C $dir checkout --quiet $commit
  Write-Host "ok  $name @ $($commit.Substring(0,7))  ($licence) - $why"
}
Write-Host "HyperFrames skills: run 'npx skills add heygen-com/hyperframes' yourself (review the skills before use)."
