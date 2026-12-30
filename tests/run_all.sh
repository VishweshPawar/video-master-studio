#!/usr/bin/env bash
# All regression tests, about 1 minute on 4 cores.   bash tests/run_all.sh          exit 0 = nothing got worse
# Needs studio/setup.sh once. Logs and pictures: tests/out/
set -uo pipefail; R="$(cd "$(dirname "$0")/.." && pwd)" || exit 1; O="$R/tests/out"; ST="$R/studio"; RUN="$ST/episodes/bench_run"; export STUDIO_FAST="${STUDIO_FAST:-0}" PATH="$ST/venv/bin:$PATH" PYTHON="$ST/venv/bin/python"; mkdir -p "$O" "$RUN"; cd "$R" || exit 1
find "$R/tests/out" -maxdepth 1 -type f \( -name '*.log' -o -name '*.rc' \) -delete
bash studio/setup.sh --check || { echo "run: bash studio/setup.sh"; exit 1; }
t(){ local n=$1; shift; "$@" > "$O/$n.log" 2>&1; echo $? > "$O/$n.rc"; }
rebuild(){ # the whole chain on a copy: stored recordings -> lines -> word times -> sound -> mouths -> small video
  set -e; for f in script shots cast direction picks; do cp "$ST/episodes/bench/$f.json" "$RUN/"; done
  (cd "$ST/voice"; python assemble.py --ep "$RUN" --cast "$RUN/cast.json" --direction "$RUN/direction.json" --picks "$RUN/picks.json"); (cd "$ST"; bash sound/build.sh bench_run)
  node "$ST/engine/render.mjs" --ep "$RUN" --mouths; node "$ST/engine/render.mjs" --ep "$RUN" --scale 0.3 --workers 4 --preset veryfast --fresh --out "$O/bench.mp4" --audio "$RUN/mix.wav"; }
# first: the rebuild beside the checks that need no new video; then the checks on the new video
t rebuild rebuild &
( t rules python tests/test_rules.py; t assets python tools/assets.py; t pace python tests/test_pace.py; t patient python tests/test_patient.py; t branches python tests/test_branches.py; t skill python .agents/skills/video-master/tools/check_skill.py; t script python .agents/skills/video-master/tools/script_check.py --selftest; for e in bench shorter nine jars noon; do t "lint_$e" node studio/direct/lint_shots.mjs $e; done; for e in shorter nine jars noon; do t "mouths_$e" node studio/engine/render.mjs --ep studio/episodes/$e --mouths; b=tests/baseline/continuity_$e.json; t "continuity_$e" node studio/direct/continuity.mjs $e $([ -f $b ] && echo --baseline $b); done; t faults node tests/faults.mjs ) & wait
( cd studio/sound || exit; t sync python sync_check.py "$O/bench.mp4" ../episodes/bench_run --small ) &
t late python tests/test_sync.py "$O/bench.mp4" studio/episodes/bench_run &
t regress python tests/regress.py --run studio/episodes/bench_run --ms "$(grep -oE '[0-9]+ ms/frame' "$O/rebuild.log" | tail -1 | cut -d' ' -f1)" & wait
bad=0; for n in rules assets pace patient branches skill script lint_bench lint_shorter lint_nine lint_jars lint_noon mouths_shorter mouths_nine mouths_jars mouths_noon continuity_shorter continuity_nine continuity_jars continuity_noon faults rebuild sync late regress; do r=$(cat "$O/$n.rc" 2>/dev/null || echo 9); if [ "$r" = 0 ]; then echo "PASS  $n   $(grep -E 'RESULT|rules:|assets:|planted|shots,|moments|likeness|must be|done ' "$O/$n.log" | tail -1 | cut -c1-150)"; else bad=$((bad+1)); echo "FAIL  $n   (tests/out/$n.log)"; grep -E 'FAIL|ERROR|^P[01]|Error' "$O/$n.log" | head -6 | cut -c1-220; fi; done
[ $bad = 0 ] && echo "ALL TESTS PASS" || echo "$bad TESTS FAILED"; exit $((bad>0))
