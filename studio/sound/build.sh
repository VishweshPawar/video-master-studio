#!/usr/bin/env bash
# bash sound/build.sh shorter   -> word times fixed in timings.json, then lipsync.json, cues.json, mix.wav from whatever voice/timings/shots exist
set -euo pipefail
cd "$(dirname "$0")"; EP="../episodes/${1:?episode name}"; PY="${PYTHON:-python3}"
NICE=(); command -v nice >/dev/null && NICE=(nice -n 10)
[ -f "$EP/voice/voice.wav" ] && [ -f "$EP/timings.json" ] || { echo "missing $EP/voice/voice.wav or $EP/timings.json"; exit 1; }
"${NICE[@]}" "$PY" fix_words.py "$EP"
"$PY" override_words.py "$EP"
"${NICE[@]}" "$PY" mix.py "$EP"
"${NICE[@]}" "$PY" cue_report.py "$EP"
