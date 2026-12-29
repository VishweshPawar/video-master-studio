#!/usr/bin/env bash
# The one setup step. Safe to run again.   bash setup.sh          install what is missing
#                                          bash setup.sh --check  only look, change nothing
# Linux, or Windows with WSL (Ubuntu). The plain-English guide is INSTALL.md.
set -uo pipefail; cd "$(dirname "$0")" || exit 1; CHECK=${1:-}; bad=0; export PATH="$PATH:$HOME/.local/bin"
row(){ if [ "$1" = 0 ]; then echo "  OK       $2"; else echo "  MISSING  $2"; bad=1; fi; }
has(){ command -v "$1" >/dev/null 2>&1; }
node_ok(){ has node && [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ]; }
py_ok(){ has python3 && python3 -c 'import sys,ensurepip; sys.exit(sys.version_info < (3, 11))' 2>/dev/null; }
cc_ok(){ has g++ && python3 -c 'import os,sys,sysconfig; sys.exit(not os.path.exists(sysconfig.get_path("include") + "/Python.h"))' 2>/dev/null; }
ff_ok(){ has ffmpeg && [[ "$(ffmpeg -hide_banner -filters 2>/dev/null)" == *" rubberband "* ]]; }
pw_ok(){ node -e "let p;try{p=require('playwright')}catch{p=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')};if(!require('fs').existsSync(p.chromium.executablePath()))process.exit(1)" 2>/dev/null; }
case "$(uname -s)" in Linux) ;; *) echo "This needs Linux. On Windows install WSL first: see INSTALL.md, step 1. (Mac: not tested.)"; exit 1;; esac
[ -f .claude/skills/video-master/SKILL.md ] || { echo "The skills folder is broken (this happens when the download was made by Windows itself). Download the repository again inside WSL: INSTALL.md, step 2."; exit 1; }

if [ "$CHECK" != --check ]; then
  need=(); has git || need+=(git); has curl || need+=(curl ca-certificates); has bzip2 || need+=(bzip2); py_ok || need+=(python3 python3-venv); ff_ok || need+=(ffmpeg)
  cc_ok || need+=(build-essential python3-dev)   # two sound tools are built on the spot
  SUDO=(); [ "$(id -u)" = 0 ] || SUDO=(sudo)
  if [ ${#need[@]} -gt 0 ] || ! node_ok; then
    has apt-get || { echo "Install these with your system's own installer, then run this again: ${need[*]} Node.js 22"; exit 1; }
    echo "== 1/5 Basic programs (your computer may ask for your password)"
    "${SUDO[@]}" apt-get update -q && { [ ${#need[@]} = 0 ] || "${SUDO[@]}" apt-get install -y -q "${need[@]}"; } || { echo "Installing the basic programs failed: see the message above."; exit 1; }
  fi
  if ! node_ok; then
    echo "== Node.js 22"; a=$(uname -m); a=${a/x86_64/x64}; a=${a/aarch64/arm64}; t=$(mktemp -d); u=https://nodejs.org/dist/latest-v22.x
    f=$(curl -fsSL $u/SHASUMS256.txt | tee "$t/sums" | grep -oE "node-v[0-9.]+-linux-$a\.tar\.gz") && curl -fsSL -o "$t/$f" "$u/$f" && (cd "$t" && grep " $f\$" sums | sha256sum -c --quiet -) || { echo "Node.js could not be downloaded"; exit 1; }
    mkdir -p ~/.local/share/node && tar xzf "$t/$f" -C ~/.local/share/node --strip-components=1 && "${SUDO[@]}" ln -sf ~/.local/share/node/bin/{node,npm,npx} /usr/local/bin/; rm -r "$t"; hash -r   # /usr/local/bin: found at once, no new window needed
  fi
  if ! pw_ok; then
    echo "== 2/5 The browser that draws the pictures"; SN=(); [ -w "$(npm root -g)" ] || [ -w "$(dirname "$(npm root -g)")" ] || SN=("${SUDO[@]}")
    "${SN[@]}" npm i -g playwright && "$(npm root -g)/playwright/cli.js" install --with-deps chromium || echo "The browser could not be installed: see the message above."
  fi
  ls /usr/share/vulkan/icd.d/lvp_icd*.json >/dev/null 2>&1 || { "${SUDO[@]}" apt-get update -q >/dev/null; "${SUDO[@]}" apt-get install -y -q mesa-vulkan-drivers >/dev/null; } || echo "Fast mode could not be installed. Normal mode still works."
  echo "== 3/5 Video and sound tools (about 2 minutes)"; bash studio/setup.sh || echo "The video tools are not complete: see the message above."
  echo "== 4/5 Speech to words with times (faster-whisper)"
  [ -x tools/venv/bin/python ] || python3 -m venv tools/venv; tools/venv/bin/python -m pip install -q faster-whisper==1.2.1 "av<18" || echo "faster-whisper could not be installed: see the message above."
  echo "== 5/5 Project map to save tokens (Graphify)"
  has graphify || { python3 -m venv ~/.local/share/graphify && ~/.local/share/graphify/bin/python -m pip install -q graphifyy==0.9.137 && "${SUDO[@]}" ln -sf ~/.local/share/graphify/bin/graphify /usr/local/bin/; } || echo "Graphify could not be installed: see the message above."
fi

echo; echo "Essential"
has git; row $? "Git                 downloads and saves the repository"
node_ok; row $? "Node.js 20 or newer runs the video engine"
py_ok; row $? "Python 3.11 or newer runs the sound tools"
ff_ok; row $? "FFmpeg              puts picture and sound together"
pw_ok; row $? "Playwright+Chromium draws the pictures"
bash studio/setup.sh --check >/dev/null 2>&1; row $? "Roblox maker        engine, voice and sound tools"
tools/venv/bin/python -c 'import faster_whisper' 2>/dev/null; row $? "faster-whisper      times words for captions and scenes"
graphify --version >/dev/null 2>&1; row $? "Graphify            finds things without reading everything"
for s in video-master roblox-short-studio ponytail faster-whisper graphify; do [ -f .agents/skills/$s/SKILL.md ]; row $? "skill $s"; done
ls /usr/share/vulkan/icd.d/lvp_icd*.json >/dev/null 2>&1 && echo "Fast mode: ready" || echo "Fast mode: not installed, normal mode works"
echo "Optional: Hugging Face account (free Qwen3-TTS voice) · ElevenLabs account (your own audio)"; echo
if [ $bad = 0 ]; then echo "READY. Now open Claude Code in this folder and say: Give me three video ideas."; else echo "NOT READY: something above is missing. Run  bash setup.sh  again, or show this list to Claude."; fi; exit $bad
