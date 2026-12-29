# Checks for this format

Scoring, gates, release criteria: `scorecard.md` in `video-master`. This page holds what is special here. The levels P0 to P3 decide what is repaired.

## 1. Before rendering
- *Retell:* someone who saw it once says what happened and why the end works.
- *Mute:* watch without sound. *Blind:* listen without picture.
- *Swap:* put the story in another world. If it still works, the world is decoration.
- *Cut:* remove any five seconds. If nobody misses them, leave them out.
- *Three stills:* hook, crisis, payoff next to each other. Different place, light and feeling?
- *Neighbour:* next to the last three videos. Different person, place, hook, ending?

| Command | Must say |
|---|---|
| `story_check.py story.json db/productions.json` | 0 FAIL |
| `pace.py --ep EPISODE` (in `studio/voice`) | OK |
| `lint_shots.mjs EPISODE` | 0 errors |
| `continuity.mjs EPISODE` | no P0, no P1. It also finds a speaker whose face is turned away for 0.8 s or more. Wanted? `allow` with `turned` and a reason |
| `lint_shots.mjs EPISODE --probe` | hints from the drawn picture: heads cropped, hidden, caption on a face. It is over-careful: look at the still before you change anything |
| `render.mjs --ep EPISODE --mouths` | PASS |
| stills: start, middle, end of every shot | looked at |

## 2. The exported file
- [ ] `sync_check.py FILE EPISODE`: RESULT PASS (no P0, P1) **without** `TEST ONLY` behind it (`--small`, `--no-asr` are for tests). It covers a frozen picture, missing cuts, size, frame rate, length, loudness, peaks, words understood, speech over background, cuts, effects, mouths, black frames
- [ ] The first frame works as a still, no empty half
- [ ] Every shot: subject clear, eyes on the right person, hands do what the line says, feet on the ground
- [ ] Captions right, not on faces, signs or the prop the line is about
- [ ] **Ten frames at full size**, among them every touch and every close-up: striped shading and a second mouth under a chin were found only there
- [ ] Nobody faces us with a shut mouth while "I" is spoken in their name (`oncam` in the sound sheet)
- [ ] Hero's clothes, hair, props and side stay the same from shot to shot
- [ ] Each plant is visible for at least 0.4 s; planned silence is silent
- [ ] Tight end: runs into the first picture or stops, nothing after it

## 3. Rights and platform
- [ ] Every voice, sound, font, picture has a source and a licence (`docs/ASSETS.md`); voices recorded on a **paid** plan if the video earns money
- [ ] No logo, official face, foreign character
- [ ] Other shape than the last upload. YouTube does not pay for mass-produced repetition
- [ ] Made-for-kids set truthfully ([rules](https://support.google.com/youtube/answer/9528076)): stories aimed at children count. It turns off personalised ads and some features. Tell him early; he clicks it
- [ ] Nothing a child could copy and get hurt

## 4. Special faults of this format -> level
| Seen | Normally |
|---|---|
| Solution never planted, or luck | P0 story |
| Same rule **and** same twist as an existing video | P0: change it |
| The thing the line is about is hidden or cropped | P1 |
| One voice for everybody without his wish | P1 |
| First 1.5 s without a face or an impossible thing | P1 |
| More than 1 s in which nothing is new and nothing was meant | P1 |
| A blink in the hook, a caption touching a sleeve | P3 to P2 |
