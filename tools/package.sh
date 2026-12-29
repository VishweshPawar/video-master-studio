#!/usr/bin/env bash
# Portable release:  bash tools/package.sh [OUTDIR]      (default dist/)
#   video-master-studio-VERSION.zip     everything needed on another machine or account, without git
#   video-master-VERSION.zip, roblox-short-studio-VERSION.zip      the two skills for a Claude account
# Only committed files go in.
set -euo pipefail; R="$(cd "$(dirname "$0")/.." && pwd)"; V="$(cat "$R/VERSION")"; O="$(mkdir -p "${1:-$R/dist}" && cd "${1:-$R/dist}" && pwd)"; cd "$R"
[ "$(git rev-parse --show-toplevel 2>/dev/null)" = "$R" ] || { echo "no git here (unzipped copy). Once: git init -b main && git add -A && git commit -m \"start from release $V\"   then run this again"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "commit first: the release holds only committed files"; git status --short | head; exit 1; }
python3 tools/assets.py; python3 .agents/skills/video-master/tools/learn.py check
N="video-master-studio-$V"; git archive --format=zip --prefix="$N/" -o "$O/$N.zip" HEAD
for p in video-master roblox-short-studio; do git archive --format=zip --prefix="$p/" -o "$O/$p-$V.zip" "HEAD:.agents/skills/$p"; done
if unzip -l "$O/$N.zip" | grep -E "\.env|/venv/|node_modules"; then echo "something private is in the ZIP"; exit 1; fi
(cd "$O"; sha256sum ./*-"$V".zip > SHA256SUMS; ls -la ./*-"$V".zip; cat SHA256SUMS)
