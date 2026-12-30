#!/usr/bin/env bash
# everything after a change of voice, pauses or shots, in the right order: shots, lint, music sheet, mix + mouths, mouth check (about 1 minute)
set -euo pipefail; cd "$(dirname "$0")"; N=noon; ST=../../studio; export PYTHON="${PYTHON:-$(cd $ST && pwd)/venv/bin/python}"
python3 build_shots.py; (cd $ST; node direct/lint_shots.mjs $N | grep -E "ERROR|shots,"); python3 build_sheet.py | grep -E "TEMPO\?|warnings"
(cd $ST; bash sound/build.sh $N > episodes/$N/build.log 2>&1 || { tail -20 episodes/$N/build.log; exit 1; }; grep -vE "^ *[0-9.]+  " episodes/$N/build.log | tail -30); (cd $ST/engine; node render.mjs --ep ../episodes/$N --mouths | tail -40)
