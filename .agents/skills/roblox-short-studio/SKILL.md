---
name: roblox-short-studio
description: Makes complete, original Roblox-style story Shorts with our own render engine, from three pitches to a checked file. Use for Roblox or "In this town" videos, blocky-character stories, their scripts, characters, worlds, shots, voices (Hugging Face Qwen or ElevenLabs), animation, sound, rendering, continuity and sync checks. Always load video-master with it. Not for trading work.
---

# Roblox Short Studio

**Load `video-master` too.** It says what good is, which flaws matter, how to score and how to learn. This skill says how such a video is made. If they disagree about quality, `video-master` wins.

## 0. Start
1. Get the repo `video-master-studio` (attach it, or unzip the release). Engine, voices, tests and lessons are there; an installed plugin alone cannot render. **The repo copy of both skills wins over installed copies.** No repo: say so, never rebuild the engine from memory.
2. `bash setup.sh` (a few minutes) until it says READY. It installs fast mode too.
3. `python3 .agents/skills/video-master/tools/learn.py start`, and look at `db/productions.json`: the next video differs from the last ones in place, hero, hook and ending.
4. New machine, new model or changed engine: `bash tests/run_all.sh` must end with ALL TESTS PASS before real work.

5. **Ask before every video:** does he give the audio or do you make it (`references/voices.md`)? Mode: the cloud uses fast by itself; on his own computer ask, fast (`STUDIO_FAST=1`) or normal. `AGENTS.md` has the words.

## 1. What makes this format work
1. **A strange rule is the door, not the story.** The story is what one person does because of it, and whom it could cost them.
2. **The first question is answered by the ending.** Solution and twist were on screen before, hidden in a joke, a prop or a number.
3. A flaw starts the trouble, its opposite ends it. *But* and *so*, never *and then*.
4. **Everybody has an own voice,** and every line a verb.
5. The voice is the clock: cuts, mouths, captions and effects hang on its word times (`"L05.w2"`), never on guessed seconds.
6. The camera is still until it has a reason. People move, the lens does not.
7. Mechanisms may be learned from others, never plot, sentences, characters or look. No Roblox logo, no official faces.

## 2. The way

| # | Step | Read | Result | Goes on when |
|---|---|---|---|---|
| 1 | Three pitches: first line, who can lose what, how it ends | `references/story.md` | message to him | **he picked one** |
| 2 | Story, script, three biggest weaknesses fixed | `story.md`, `worlds-cast.md` | `videos/NAME/story.json` | `story_check.py` 0 FAIL, **gate 1, his yes** |
| 3 | People and places: spec cards, one still each | `worlds-cast.md`, `production.md` 3 | cards, stills | told apart, faces readable |
| 4 | Voices: casting sheet, recording, quicker pace | `references/voices.md`, then `elevenlabs.md` | word times | pace OK, he has heard it, **gate 2** |
| 5 | Shot plan, then blocking | `direction.md`, `production.md` 5 | `shots.json` | lint 0 errors, **continuity 0 P0/P1**, stills looked at |
| 6 | Sound: effects, places, music, mix | `sound.md` | `mix.wav` | words clear |
| 7 | First complete render | `production.md` 6 | mp4 | **gate 3** (independent reviewer) |
| 8 | Repair P0 and P1, render only what changed | `continuity.md`, `checks.md` | mp4 | release criteria, **gate 4** |
| 9 | Hand over, learn | `video-master` `learning.md` | rows in `db/`, commit | `learn.py check` OK |

Steps 1 and 2 are cheap, 7 is not: **nothing is rendered in full before the script and the shot plan are strong.** He asked for something small ("give me hooks")? Do only that part.
Steps 3 to 7 have a tested command each: `references/production.md`. Do not improvise the pipeline.

## 3. Which file holds what
| Need | Read |
|---|---|
| Exact commands, a new episode, a new world, rebuilding | `references/production.md` |
| Idea, hook, plot, twist, script fields | `references/story.md` |
| Characters, costumes, places, props, rights | `references/worlds-cast.md` |
| Shots, camera, blocking, acting, cutting, effects | `references/direction.md` |
| Nothing passes through anything: planning and the check | `references/continuity.md` |
| Which voice method, and Qwen3-TTS with patience | `references/voices.md` |
| Voices with ElevenLabs, pace, replacing a line | `references/elevenlabs.md` |
| Music, effects, mix | `references/sound.md` |
| Checks on the finished file | `references/checks.md` |
| What made the pictures good and must not be lost | `references/quality.md` |
| Two finished videos compared, how we worked | `references/workflow.md` |
| Measured hits and references | `references/evidence.md`, `references/cases.md` |
| Complete examples | `examples/worked-example.md`, `examples/story.json`, `examples/nine-mountains.json` |
| Formats of all engine files, poses, faces, sets, props | `studio/CONTRACT.md`, `studio/engine/README.md` in the repo |
| Mistakes, decisions, experiments, reviews, productions | `db/*.json` through `learn.py` |

## 4. Answers to questions that come up every time
| Question | Answer |
|---|---|
| How long? | 45 to 90 s. Longer only if new things keep happening. Under 60 s: one twist |
| How fast? | Lively: about 3.55 words a second over the whole video, pauses included (fine: 3.25 to 4.1). `pace.py` shortens the pauses, then speeds the voice up by as much as 1.25x, pitch unchanged. His own recordings too |
| Straight or jumping in time? | Straight, unless told straight it gets worse |
| "In this town..."? | At most one video in four |
| How many people? | Two or three who matter |
| Funny or sad? | Laugh in the first third, feeling in the last; the joke hides the plant |
| Effect or acting? | Acting. An effect only if it shows cause and result |
| Two rules in the world? | Delete one |
| His taste against a reference? | His taste |
| Fault seen: fix it? | Level first (`priorities.md`). P0, P1 yes. P2, P3 no, even if cheap |

## 5. Hard limits
No paid generation without his yes · no voice of a real person without a written yes · no voice from a free ElevenLabs plan in a video that earns money · no watermark, borrowed character or unclear licence · no download around a block · one heavy job at a time · never overwrite an episode, recording or approved setting: new name, or the quality lock.
