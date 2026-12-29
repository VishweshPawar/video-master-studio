#!/usr/bin/env bash
# Rebuild "Nine Mountains, and She Counts Ten" from a fresh clone: recording -> lines -> word times -> shots -> sound -> picture -> checks.
# Run studio/setup.sh once first.   bash rebuild.sh            full video in studio/out/nine-mountains.mp4 (about 18 min on 4 cores)
#                                        bash rebuild.sh --no-render   everything except the long render (about 8 min)
#                                        SCALE=.3 bash rebuild.sh        small and quick (about 7 min), to prove that everything still builds
set -euo pipefail; HERE="$(cd "$(dirname "$0")" && pwd)"; ST="$(cd "$HERE/../../studio" && pwd)"
[ -x "$ST/venv/bin/python" ] || { echo "run: bash studio/setup.sh"; exit 1; }
export PATH="$ST/venv/bin:$PATH" PYTHON="$ST/venv/bin/python"; EP=../episodes/nine; quiet(){ grep -v -i "hf_token\|IP address\|unauthenticated" || true; }
echo "== voice: cut the recording into lines"; cd "$ST/voice"; mkdir -p $EP/voice takes_adam; rm -rf $EP/voice/pre
cp refs/nine_L29_line.wav $EP/voice/L29.wav                    # the mountain's "Shhh" as mixed (our own sound, not part of the recording)
python3 cut_lines.py --ep $EP --out takes_adam --picks picks_adam.json --keep L29 --cuts cuts_adam.json --files takes_adam/full.mp3 2>&1 | quiet
python3 prep_adam.py 2>&1 | quiet
python3 assemble.py --ep $EP --cast cast_adam.json --direction dir_nine.json --picks picks_adam.json 2>&1 | quiet | tail -3
echo "== word times"; (cd ../sound && python3 fix_words.py $EP | tail -3)
echo "== shots, footsteps, music, mix, mouths"; bash "$HERE/build_all.sh"
[ "${1:-}" = "--no-render" ] && { echo "DONE (not rendered)"; exit 0; }
echo "== render"; cd "$ST/engine"; mkdir -p ../out
node render.mjs --ep $EP --scale "${SCALE:-1}" --workers 3 --out ../out/nine-mountains.mp4 --audio $EP/mix.wav | tail -3
echo "== sync check"; cd ../sound; python3 sync_check.py ../out/nine-mountains.mp4 $EP $([ "${SCALE:-1}" = 1 ] || echo --small) | tail -30
