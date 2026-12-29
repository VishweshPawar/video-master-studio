# Making the video: the exact recipe

This is the route that made "Nine Mountains, and She Counts Ten" (102 s, 65 shots, 27 Dec 2026). Follow it in order. Do not swap in another tool without a side-by-side test he judges.

## 0. Get the machine (every new session or account)
Everything is in the private repo `video-master-studio` (or its release ZIP). Installing: `INSTALL.md`, problems and rebuilding: `docs/REBUILD.md`.
1. `bash studio/setup.sh` until READY. Needs Linux, Node 20+, Playwright with Chromium, FFmpeg with rubberband. No GPU.
2. `bash tests/run_all.sh` -> ALL TESTS PASS. It rebuilds the benchmark from the stored recordings and compares pictures, sound and checks with the approved state.
3. Rebuild a finished video if you want to see everything run: `bash videos/nine-mountains/rebuild.sh` (about 18 minutes).

Shortest complete example of an episode: `studio/episodes/bench/` (5 lines, 7 shots, 3 people, 2 places). Copy its form.

## 1. A new episode: files
| What | Where | Made by |
|---|---|---|
| story | `videos/NAME/story.json` | you, `references/story.md` |
| engine script, cast, voice directions, recording script | `studio/episodes/NAME/`, `studio/voice/cast_NAME.json`, `dir_NAME.json` | `to_studio.py` |
| his recording | `studio/voice/takes_NAME/full.mp3` (commit it) | him |
| shot list | `videos/NAME/build_shots.py` | you (copy Nine's, keep the helpers) |
| score, wind, flashback sound | `videos/NAME/build_sheet.py` | you |
| new world | `studio/engine/src/NAME.js` | you |

## 2. Story to recording script
Only after he picked a pitch and gate 1 passed.
```
K=.agents/skills/roblox-short-studio
python3 $K/tools/story_check.py videos/NAME/story.json $K/db/productions.json
python3 $K/tools/to_studio.py videos/NAME/story.json studio NAME --recording elevenlabs
```
It writes the casting sheet `voices.json` and the texts for the recording. Casting, tags, rights, credits: `elevenlabs.md`.

## 3. The new world (test the hardest thing first)
- `engine/src/NAME.js` like `nine.js`: set builders, props (`NPROPS`), held things (`NHOLD`), light presets (`NPRESETS`).
- Register: `sets.js` (import + `SETS`), `light.js` (presets), `props.js` (props). People: the cast table in `chars.js`. Poses: `pose.js`. Giant creatures: `mountain.js` shows how.
- New effect sounds: follow `sound/sfx_alp.py`.
- Read `engine/README.md` and `studio/CONTRACT.md` for what already exists.
- Show him one still of each new character and place early.

## 4. Voice in
```
cd studio/voice; V=../venv/bin/python; EP=../episodes/NAME
$V cut_lines.py --ep $EP --out takes_NAME --picks picks_NAME.json --files takes_NAME/*.mp3
$V pace.py --ep $EP --picks picks_NAME.json --out picks_fast.json
$V assemble.py --ep $EP --cast cast_NAME.json --direction dir_NAME.json --picks picks_fast.json
(cd ../sound && ../venv/bin/python fix_words.py $EP); $V pace.py --ep $EP
```
- Read the report of `cut_lines.py`: words `NOT in the script` are dropped (names read aloud), `CHECK WORDS`, `CHECK SPEAKER`, `MISSING`. A doubled word inside a line is cut by hand (`prep_adam.py` shows how).
- A sound that is not speech: wav into `episodes/NAME/voice/Lxx.wav`, `--keep Lxx`, and `"sound": true` for that speaker in the story cast.
- Wanted pauses: `"hold": true` on the line. The first `pace.py` needs timings: run `assemble.py` once with the plain picks if there are none.

From now on the real voice is the clock. Every change to it means rebuilding sound; only changed shots are rendered again.

## 5. Shots, sound, mouths
- `node studio/direct/continuity.mjs NAME` must be free of P0 and P1 before any long render (`continuity.md`).
- Every shot time hangs on a word (`"L05.w2"`, `"L05.e+0.2"`). Every shot has a written WHY. `fr(point, height, fov, side, sx, sy)` puts the subject where you want it.
- Copy `videos/nine-mountains/build_all.sh`, change `N=`. It runs: shots, lint (0 errors), footfalls, music sheet, mix + lip sync, mouth check.
- Narrator says "I" while the character faces us: give them mouth movement (`oncam` in the sheet; words counted from 0).
- Stills: `cd studio/engine; node render.mjs --ep ../episodes/NAME --stills 7.05,61.9 --scale .5 --out /tmp/s` or `--shot S01,S02`. **Look at start, middle and end of every shot.** Fix, repeat.
- Mute test and "tell the story back from pictures only" by a fresh reviewer (brief: `reviewer.md` in `video-master`).

## 6. Render and check
```
cd studio/engine; EP=../episodes/NAME
node render.mjs --ep $EP --mouths                     # PASS before the long render
node render.mjs --ep $EP --workers 3 --out ../out/NAME.mp4 --audio $EP/mix.wav     # about 16 min for 100 s on 4 cores
cd ../sound && ../venv/bin/python sync_check.py ../out/NAME.mp4 $EP      # RESULT: PASS
```
- Run one heavy job at a time.
- Changed something? Run the same command again: pieces whose shots, words and engine did not change are taken from `OUT.mp4.parts/`. `--fresh` draws everything.
- Then look at **at least ten frames at full size**.
- Gates 3 and 4 by a fresh reviewer. Fix, render the changed parts, check the fixes again.

Reference numbers of Nine (same checks): 25 pass, 1 warn, 0 fail in sync_check; cuts 64/64 exact; -14.0 LUFS; true peak -1.6 dB; speech recognition error 2 %; 65 shots, median 1.44 s, 6 moving.

## 7. Hand over
Send the file, the scores, and the weak spots in plain words. Then do the learning routine (`video-master`, `SKILL.md` section 6 and `learning.md`). It is part of the job, not an extra.

## Back up as you go
Sessions can stop (usage limit, restart, agents that cannot be woken). Commit and push after each step: story, voice, stills, sound, delivery.
