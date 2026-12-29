#!/usr/bin/env bash
# One-time setup of the video engine. About 1 minute and 0.6 GB. Safe to run again.
# Needs: Linux (or WSL/macOS), Node 20+, Python 3.10+, FFmpeg with the rubberband filter, Playwright with Chromium.
# Downloads only from PyPI and GitHub, both open in a standard Claude cloud environment.
#   bash studio/setup.sh            everything a video needs
#   bash studio/setup.sh --check    only report what is missing
set -euo pipefail; cd "$(dirname "$0")"; bad=0; say(){ echo "MISSING: $1"; bad=1; }
for c in node ffmpeg ffprobe curl python3 tar; do command -v $c >/dev/null || say "$c"; done
command -v node >/dev/null && { [ "$(node -p 'process.versions.node.split(".")[0]')" -ge 20 ] || say "Node 20 or newer"; }
[[ "$(ffmpeg -hide_banner -filters 2>/dev/null)" == *" rubberband "* ]] || say "ffmpeg with the rubberband filter (Ubuntu: apt install ffmpeg)"
node -e "try{require('playwright')}catch{require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright')}" 2>/dev/null || say "playwright (npm i -g playwright && npx playwright install chromium)"
A=voice/models/asr; have(){ [ -s "$1" ] && echo "$2  $1" | sha256sum -c --quiet - 2>/dev/null; }
S1=9177a9146cf32ee0cc8152276ef95116f312018d316be37ccf57f7efea81fc1a; S2=450e56bd2f036fe5b6aa821865838cc5aa9d8b0106134ce9a9ba0664abe6cd10
if [ "${1:-}" = --check ]; then
  [ -x venv/bin/python ] && venv/bin/python -c 'import numpy,scipy,soundfile,librosa,pyloudnorm,pocketsphinx,pyworld,sherpa_onnx,onnxruntime,PIL' 2>/dev/null || say "Python packages (run studio/setup.sh)"
  { have $A/model.int8.onnx $S1 && have $A/tokens.txt $S2; } || say "speech model (run studio/setup.sh)"
  [ $bad = 0 ] && echo READY; exit $bad
fi
[ $bad = 0 ] || exit 1
[ -x venv/bin/python ] || python3 -m venv venv 2>/dev/null || { command -v uv >/dev/null && uv venv -q venv; } || { echo "MISSING: python3-venv or uv"; exit 1; }
if command -v uv >/dev/null; then uv pip install -q --python venv/bin/python -r requirements.txt; else venv/bin/python -m pip install -q -r requirements.txt; fi
if ! { have $A/model.int8.onnx $S1 && have $A/tokens.txt $S2; }; then
  N=sherpa-onnx-nemo-parakeet_tdt_ctc_110m-en-36000-int8; rm -rf $A.part; mkdir -p $A $A.part
  curl -fsSL --retry 4 -o $A.part/m.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/$N.tar.bz2
  tar xjf $A.part/m.tar.bz2 -C $A.part; mv $A.part/$N/model.int8.onnx $A.part/$N/tokens.txt $A/; rm -rf $A.part
  have $A/model.int8.onnx $S1 && have $A/tokens.txt $S2 || { echo "speech model: wrong checksum"; exit 1; }
fi
# librosa compiles parts of itself on first use and stores them. A damaged store (seen once, 27 Dec 2026; likely two programs writing at the same moment) makes every later run crash.
# So: fill it here, alone, with a real small job; damaged store -> delete it and fill it again.
warm(){ venv/bin/python ../tests/test_pace.py >/dev/null 2>&1; }
warm || { find venv -name '*.nb[ic]' -type f -delete; warm; } || { echo "voice tools do not run: venv/bin/python ../tests/test_pace.py"; exit 1; }
echo READY
