#!/usr/bin/env bash
# Clone the vetted third-party tools into ./third_party at the reviewed commit. Nothing is installed globally.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p third_party
grep -v '^#' scripts/third-party.lock | while IFS='|' read -r name url commit licence why; do
  [ -z "$name" ] && continue
  if [ ! -d "third_party/$name/.git" ]; then git clone --quiet "$url" "third_party/$name"; fi
  git -C "third_party/$name" fetch --quiet origin "$commit" 2>/dev/null || git -C "third_party/$name" fetch --quiet origin
  git -C "third_party/$name" checkout --quiet "$commit"
  echo "ok  $name @ ${commit:0:7}  ($licence) - $why"
done
echo "HyperFrames skills: run 'npx skills add heygen-com/hyperframes' yourself (review the skills before use)."
