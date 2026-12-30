# Voices with ElevenLabs

The standard way (`voices.md`): the owner makes the audio, you fit the pictures to it. Checked 27 Dec 2026 with the ElevenLabs connector and the official help pages.

## 0. Rights first (blocks a release)
- **Free plan: no commercial use.** Speech made on it may not be used in a video that earns money, needs "elevenlabs.io" in the title elsewhere, and **stays that way after an upgrade** ([help page](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)). Final voices are made while a paid plan is active; free credits are for tests.
- `account_get_usage` (free call) shows plan and credits left. Look before every job. Prices change: read the plan page, do not quote from memory.
- Never clone a real person without a written yes. A voice from the Voice Library may be removed by its owner: note name and id.

## 1. Casting sheet -> `studio/episodes/NAME/voices.json`
One row per speaker. No generic voice for everybody (only if the owner asks for it, as in Nine).
```
{"etta": {"voice": "NAME IN ELEVENLABS", "voice_id": "...", "model": "eleven_v4", "type": "girl, 14, quick, bright, swallows ends of words",
          "tags": "[quick, lively]", "say": {"Etta": "/ˈɛtə/"}, "sample": "voice/refs/etta.wav", "plan": "paid|free", "date": "2026-12-27"}}
```
- Find voices with `creative_list_voices` (free): language, gender, age, `use_cases: ["characters_animation"]`. Listen to the `preview_url`s, or send three per role to the owner. He picks.
- Speakers differ in at least two of: pitch, speed, roughness, rhythm. The narrator is a person telling a friend.
- Nothing fits: `creative_design_voice` (costs credits) from a description and a real line of the script.
- The sheet stays with the series: same person, same voice id, same tags, every episode.

## 2. Script for the voice
`tools/to_studio.py` writes two texts: `dialogue-one-go.txt` (all) and one block per speaker. Each line starts with its feeling and the pace tag of its voice, `[proud, quick, lively]`; lines with `hold` have no pace tag. Other tags for one voice: change `tags` in `voices.json`, delete the two texts, run it again. Rules for `eleven_v4`:
| Want | Write |
|---|---|
| Feeling, way of speaking | `[nervous]`, `[whispers]`, `[mischievously]` before the words; holds until the next tag. How it is *said*, not what somebody does (`[pacing]` is not performed) |
| Reaction | `[gasps]`, `[laughs]`, `[sighs]` |
| Quick pace | `[quick, lively]` and short sentences. **v4 has no speed setting.** Do not write `[slowly]` or `...` without a reason |
| Wanted pause | `[short pause]`, `[pause]`, and `"hold": true` on that line in `script.json` so nothing shortens it |
| Stress | one word in CAPITALS |
| Interrupting | `[interrupting]`, sentence before it ends with `-` |
| Name read wrong | IPA between slashes: `/ʃɪˈvɔːn/`. Captions keep the normal spelling |
Two takes of the hook, the joke and the last line; one take elsewhere.

## 3. Recording: two ways
**A. Per speaker (standard).** Each speaker's lines in one text, one voice, one file. Better acting than single words, own voice for everyone, one bad line is replaced alone.
**B. One go.** The whole story with one or several voices in the ElevenLabs app (Studio or dialogue), one file back.

Who presses the button? The owner in his app, or Claude with the connector: `account_get_usage` -> `creative_generate_speech` with `estimate_only: true` -> tell him the credits -> **his yes** -> generate, one take (`generations_count: 1`) -> poll the status -> download link. Never call it again to "retry": it charges again. In a cloud container the download may be blocked: then he uploads the file.

Keep the original file in the repo: `studio/voice/takes_NAME/` as mp3 or flac (**wav files are not committed**: `ffmpeg -i take.wav take.flac`), add a group with voice, plan and licence to `config/assets.json`, then `tools/assets.py --accept`: an unregistered recording makes the tests fail. It is an asset, see `docs/ASSETS.md`.

## 4. File to timeline (run in `studio/voice`)
```
V=../venv/bin/python; EP=../episodes/NAME
$V cut_lines.py --ep $EP --out takes_NAME --picks picks_NAME.json --files takes_NAME/*.mp3      # finds each line, drops names read aloud
$V assemble.py --ep $EP --cast cast_NAME.json --direction dir_NAME.json --picks picks_NAME.json   # first timeline, pace.py needs it
$V pace.py --ep $EP --picks picks_NAME.json --out picks_fast.json                                # shorter pauses, little tempo, keeps "hold"
$V assemble.py --ep $EP --cast cast_NAME.json --direction dir_NAME.json --picks picks_fast.json
(cd ../sound && $V fix_words.py $EP)
$V pace.py --ep $EP                                                                             # OK = 1.3 to 1.65 x normal
```
Cast entries are `"raw": true`: no effects, only low cut, little tempo, level. Save the final cut points (`--cuts`, like `cuts_adam.json`), so a rebuild is identical.

## 5. Too slow? In this order
Fewer words -> shorter sentences -> new take with a quicker tag or a livelier voice -> `pace.py` picks (pauses) -> tempo up to 1.25.
Measured on Nine: pauses and tempo (then 1.12 at most) alone gave 1.14 x normal, 102 s -> 90 s, all words still understood. The rest has to come from script and acting. **No number says whether it sounds good: he listens before pictures are built.**

## 6. Replace one line
Record only that line with the same voice id and tags -> put the file into `takes_NAME/` -> run `cut_lines.py` with both files (it takes the best match) -> assemble -> rebuild sound -> render again: only the shots with changed words are drawn.

## 7. No ElevenLabs?
Free, on this computer: `studio/voice/setup_local_voices.sh`, `voice/act.py` (Qwen3-TTS, Apache 2.0). Rejected twice as final voice by the owner: use it for timing tests only.
