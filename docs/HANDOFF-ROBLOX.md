# Handoff: Roblox videos and Shorts, our mistakes and what we do about them

Written 30 Dec 2026 from the mistake logs (`db/`), the Git branches and recent chat records. The automatic tests passed on 30 Dec; no video was re-watched.

**70 mistakes recorded:** 25 fixed and proven, 39 have a rule but are not proven yet, 2 still open, 4 came back after a fix.

## 1. Read this first: problems that are still live
1. **Voice rights.** The voices of Nine Mountains and Forty Jars were probably made on a free ElevenLabs plan. For Noon the plan is not known. On a free plan you may not earn money with the video and ElevenLabs must be credited.
2. **Story is still the weakest point.** A reviewer's good score has been wrong once (L01). No viewer numbers are recorded for any video, and no opinion from you on Forty Jars or Noon.
3. **The target of 8.0 was not reached** by the last reviews: Nine 7.7, Forty Jars 7.9, Noon 7.7. The last fixes were not scored again.
4. **Many rules are not proven yet** (see the State column). The ones marked 👀 or 📏 depend on someone remembering.

Fixed on 30 Dec: the Noon work, your faster speed (1.42 x normal talk, about 3.55 words a second) and the story-pitch test are now in `main`.

## 2. The mistakes that hurt most

| What went wrong | What we did | What we do now |
|---|---|---|
| Story and hook were weak, twice | Stopped trusting our own judgement | Three pitches, you pick, then build |
| Voices sounded robotic | Switched to ElevenLabs recordings | Ask before every video who makes the audio |
| Videos felt slow (came back) | Measure speed over the whole video | Speed checked by a program: 1.42 x normal talk |
| Sync and mouths off, while checks said PASS (came back) | Fixed the checks and tested them with planted faults | Check the finished picture, not only the data |
| Things hidden, floating or going through each other | Program checks for bodies and walking | Full-size stills of every touch and held object |
| Time and tokens spent on tiny details | Ranked faults P0 to P3 | Fix only P0 and P1: one review, one fix round, one final render |
| Lessons left outside the main copy | Logs in `db/`, committed after each job | Every job starts by listing work that is not in `main` |

Your words that changed how we work:
- "I can see substantial improvement in the video quality, but the story and storytelling and the hook is literally shit." (Nine Mountains)
- "Make the default speed of Roblox videos to 1.25x or adjust according to you but it should not feel slow." (29 Dec)

## 3. What must happen on every video, so it does not happen again
1. Run `python3 .agents/skills/video-master/tools/learn.py start` and read the open mistakes.
2. Ask: will you give the audio, or should I make it? On your own computer also ask: fast or normal. In the cloud fast is used.
3. Search whether the idea already exists. Give three pitches. **You pick.**
4. Check the voice speed before making pictures.
5. Look at a still of every shot: who and what the line is about, hands on things, faces readable, numbers right. A reviewer tells the story back from pictures only.
6. Before the long render: shot check, continuity check, mouth check. No P0 or P1 left.
7. After the render: sync check, then at least ten full-size frames. Say what was tested and what was not.
8. One video file, at most one review and one fix round. Test videos 30 seconds or less.
9. Title, description and tags, with no voice credit in them (but see the free-plan problem in section 1). Save a picture sheet with `tools/snapshots.py`; never put the video in Git.
10. Save every new lesson with `learn.py`, run `bash tests/run_all.sh` if code changed, commit, and **make sure it reaches `main`**.

## 4. Every mistake, one by one
**Guard:** 🤖 a program catches it (at least in part) · 👀 someone has to look · 📏 only a written rule. The last two can be forgotten more easily.
**State:** Fixed = shown in a test or finished video · Not proven yet = rule in place · OPEN = not solved · CAME BACK (n) = happened again.

### Story and hook

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| L01 | Nine Mountains: you said the story and hook were "literally shit", although the reviewer had scored them 8 of 10. | Three story ideas first; you pick. Nothing is built before that. | Your pick counts more than the reviewer's score. | 📏 rule only | OPEN |
| M05 | Weak hook and story ("Every lie makes you shorter"): a list of examples plus a moral. | A story needs a flaw, a want, a person at risk, a planted trick and a looping end. | Story questions at the first gate; story_check.py checks the form, not whether it is good. | 👀 look | Not proven yet |
| M16 | 23 Shorts already used the same rule; one had the same rescue and two of our jokes. | Search the rule and the solution in three wordings before writing. | The search result is written in the report. | 📏 rule only | Not proven yet |
| L07 | A fix after review made a new plot hole. | Look again at what a fix changed, if it touched the story. | Second look at each gate. | 👀 look | Not proven yet |

### Voice and speed

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| M04 | Monotone voice: no feeling, no breaks, no anger or fear. | Several voices; every line gets a feeling and a pause. | check.py measures the spread of the voice; you listen to samples. | 🤖 program | Not proven yet |
| L02 | Computer-made voices rejected: "Voice is not good". | Nine was finished with an ElevenLabs recording. | ElevenLabs or your own recording; free local voices are for timing tests. | 📏 rule only | Fixed |
| L03 | Recording was slow, speaker names were read aloud, a word was doubled. | Extra words are dropped, pauses capped, voice sped up a little. | voice/pace.py measures the pace. | 🤖 program | CAME BACK (2) |
| M12 | A pace number was passed on without counting it; videos stayed slow. | Counted words per second in real hits. | pace.py on every video. | 🤖 program | CAME BACK (2) |
| M21 | Nine lines had to be sped up 1.40 times. | Ask for a fast voice in the recording itself. | Voice report flags too much speeding up. | 🤖 program | OPEN |
| M25 | Speed was measured inside the lines only, so long silences were missed. | Measure the whole video, pauses included. | voice/pace.py. | 🤖 program | Not proven yet |
| M31 | The "make it quicker" step made the voice slower and still said OK. | A limit is now only a ceiling. | tests/test_pace.py. | 🤖 program | Fixed |
| L22 | The speed tag was not in the text that gets pasted into ElevenLabs. | What the voice must do stands in the text it reads. | Read the text before recording. | 👀 look | Not proven yet |
| M24 | A good line was called flat because of one wrong measurement. | Never ask for a new take on one number. | Second measurement for every flagged line. | 👀 look | Not proven yet |
| L23 | The free Hugging Face voice demo refused some runs. Cause unknown. | Treat it as unreliable. | Other voice methods stay ready. | 📏 rule only | Not proven yet |
| M34 | The Qwen tool asked Hugging Face about 80 times in three minutes. | Wait at least 60 seconds, longer after each refusal. | tests/test_patient.py. | 🤖 program | Fixed |

### Sync (sound, mouths, captions)

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| M08 | Weak audio and sync: effects placed by guessed times, thin music. | The real voice's word times drive everything. | sync_check.py and the mouth check. | 🤖 program | CAME BACK (3) |
| L04 | Captions and mouths ran late. | Letter-by-letter word timing. | fix_words.py and sync_check.py. | 🤖 program | Fixed |
| L14 | Voice said "I" while the mouth stayed shut, then moved for half the sentence. | Mouth range set for narrator-as-character lines. | A mouth strip of every line is looked at. | 👀 look | Not proven yet |
| M18 | A caption came 0.85 s late although the check said PASS. | Every loud voice must have a word on it. | sync_check.py. | 🤖 program | Not proven yet |
| M23 | Mouths froze in 7 of 15 lines; the check passed twice. | Sync is proven only in the finished picture. | render.mjs --mouths, then mouth strips. | 🤖 program | Not proven yet |
| L05 | The sync check reported three faults that were not there. | Sharpened it. | A changed check must still fail on a planted fault (tests/test_sync.py). | 🤖 program | Fixed |
| M26 | The sync check called a harmless 0.12 s shift a serious fault. | Fixed the search range. | tests/test_sync.py: harmless passes, real fails. | 🤖 program | Fixed |

### Picture and camera

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| M01 | First AI pictures (OpenArt) rejected as bad. | That look is not used again. | Agree the look from real hit videos first. | 📏 rule only | Not proven yet |
| M02 | The free image plan puts a watermark on pictures. | Check plan, cost and licence before choosing a tool. | Look at the corners of every picture. | 👀 look | Not proven yet |
| M03 | "Very mediocre": awkward zooms and angles. | Camera stays still unless there is a written reason. | Shot check counts moving shots. | 🤖 program | Not proven yet |
| M06 | Weak cuts: one sentence, one picture. | Cut on information, reaction and action. | Every cut has a reason in the shot list. | 👀 look | Not proven yet |
| M07 | Bland graphics: flat light, empty sets. | Film light, full sets, people who react. | check.py stills and the visual bar. | 🤖 program | Not proven yet |
| M13 | First pictures burnt out: white faces. | Brightness limits. | check.py stills. | 🤖 program | Not proven yet |
| L12 | Dark stripes on shaded faces, seen only at full size. | Fixed the shading code. | Look at full-size frames. | 👀 look | Not proven yet |
| L13 | A second mouth appeared under the chin. | Fixed the face texture. | Look at full-size frames. | 👀 look | Not proven yet |
| L10 | Blinks in the hook and on key looks. | No blinks near cuts. | Look at still pictures. | 👀 look | Not proven yet |
| L28 | Night bedroom so dark that faces were hard to read. | A fill light for talking shots at night. | Read the eyes at phone size. | 👀 look | Not proven yet |
| M36 | Clothing words (MAYOR, PIZZA) became black blots; the picture test still passed. | Text is drawn larger, then shrunk. | Look at the compare picture, not only the score. | 👀 look | Fixed |

### Staging: who and what is visible

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| L08 | Script events could not be seen in the pictures. | A reviewer tells the story back from pictures only. | Watch with sound off. | 👀 look | Not proven yet |
| L09 | Key moments were under 1 second. | Minimum length for big moments. | Build warning and review. | 🤖 program | Not proven yet |
| M14 | Jokes were hidden behind other things. | The subject must be the clearest thing in the picture. | Engine "blocked" probe, then stills. | 🤖 program | CAME BACK (2) |
| M17 | The hero's head was out of the picture in six shots. | One owner for each number. | Stills after every engine change. | 👀 look | Not proven yet |
| M19 | Body or eyes said something different from the line. | For every line: who does the verb, with eyes and hands. | One still per line, read with the line. | 👀 look | Not proven yet |
| L15 | Captions covered small faces and props. | Caption height set per shot. | Stills with captions. | 👀 look | Not proven yet |
| L21 | Speakers faced away for a whole shot and every check passed. | Nearer person toward the camera. | continuity.mjs checks speakers' faces. | 🤖 program | Fixed |
| L27 | A line talked about someone who was not in the picture. | Show that person in the same shot or cut to them. | For every he, she, they: find them in the still. | 👀 look | Not proven yet |
| L29 | Hands were outside the narrow phone frame. | Read hand positions from the engine first. | Still before building. | 👀 look | Not proven yet |
| L06 | The converter lost 6.7 s of silent action. | Silent action time is now carried over. | to_studio.py prints the gaps. | 🤖 program | Fixed |

### Bodies and objects

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| L11 | Hands went through sleeves; a lamp sank into a coat. | Every touch looked at in full size. | At least 10 full-size frames. | 👀 look | Not proven yet |
| L19 | A body sank into a crate; two reviews missed it. | A program now checks bodies and objects. | continuity.mjs before every full render. | 🤖 program | Not proven yet |
| M20 | A tiny character floated beside a hand and popped in from nowhere. | A carried person is attached to the hand. | Stills of every shot where two people touch. | 👀 look | Not proven yet |
| L25 | Three walks stood still: they ended before the shot began. | A walk starts at a word time. | lint_shots.mjs, planted fault test. | 🤖 program | Fixed |
| L26 | 40 jars on screen while the voice said 39. | Same object with other settings gets its own name. | Count on a still whenever a line has a number. | 👀 look | Fixed |
| L30 | Jars hung in the air above the hand, twice. | Fixed the position. | Full-size still of everything held. | 👀 look | Fixed |
| L24 | All sound effects were 40 dB too quiet. | One unit for loudness. | Compare effects with the voice. | 👀 look | Fixed |

### How we worked (time, checks, computer)

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| M09 | Three videos with the same basic faults were shown to you. | Gates and a reviewer. | Nothing goes out with a blocking fault. | 📏 rule only | Not proven yet |
| M10 | A render took over an hour. | Time a few frames first. | Over 20 minutes needs a cheaper way or your yes. | 📏 rule only | Not proven yet |
| M11 | YouTube blocks video download here. | Do not work around it. | Use transcripts or watch in a browser. | 📏 rule only | Not proven yet |
| M15 | The computer ran out of memory twice. | One heavy job at a time. | Check free memory first. | 📏 rule only | Not proven yet |
| M22 | Several workers at once ran out of memory and blocked each other. | One agent makes, one reviewer checks. | Your rule. | 📏 rule only | Not proven yet |
| L16 | A file was deleted while a test used it. | Never delete what a running job uses. | Rule only. | 📏 rule only | Not proven yet |
| L17 | Lessons of a session were not saved in the skill. | Lessons go into db files and are committed. | Saving is part of finishing a job. | 📏 rule only | Not proven yet |
| M27 | Approved settings had no effect: the engine did not read them. | The engine reads them. | tests/regress.py fails if a setting is changed. | 🤖 program | Fixed |
| M28 | The file check passed a frozen picture, wrong size and a missing speech check. | A check that did not run is not a pass. | tests/test_sync.py. | 🤖 program | Fixed |
| M29 | Quality limits could be loosened without you. | Only clearly stricter changes are free. | tests/test_rules.py. | 🤖 program | Fixed |

### Installing and saving

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| L18 | A fresh copy could not build the video. | Added setup and rebuild scripts. | Test from a fresh copy after engine changes. | 👀 look | Fixed |
| L20 | Setup failed where huggingface.co is blocked. | Models come from other hosts. | setup.sh --check. | 🤖 program | Not proven yet |
| M30 | A ZIP copy could not save lessons (it needed git). | Fixed and tested from a ZIP. | Release checklist. | 👀 look | Fixed |
| M32 | The way back to old versions depended on tags that never reached GitHub. | Versions are listed by commit. | After a push, look at what the server has. | 👀 look | Fixed |
| M33 | A fresh install could crash in every voice step. | Setup fills and repairs the store. | setup.sh and tests. | 🤖 program | Fixed |
| M35 | Setup failed on an empty computer although we said it installs everything. | Fixed the script. | Test on an empty system before saying it works. | 👀 look | Fixed |
| M37 | Fast and normal mode could have been mixed in one video. | The mode is part of each saved piece. | Identical-file test. | 👀 look | Fixed |

### Found in "I Trained at Noon"

| ID | Mistake | What we did | What stops it now | Guard | State |
|---|---|---|---|---|---|
| L31 | People "try to lift" a spoon or crown but never touch it. | New lifting poses. | Still of every shot with a lifting word. | 👀 look | Fixed |
| M38 | A castle stopped 1.4 s before the voice said "stopped". | Tied the stop to the right word. | Still just before and on the word. | 👀 look | Fixed |
| M39 | Finished work stayed on side branches, so new chats did not get your faster speed or the newest lessons. | Put it all into main. | learn.py start lists work that is not in main (tests/test_branches.py). | 🤖 program | Fixed |

## 5. Where things are
| What | Where |
|---|---|
| Rules for every chat | `AGENTS.md` |
| How a video is judged | `.agents/skills/video-master/SKILL.md` |
| How a Roblox video is made | `.agents/skills/roblox-short-studio/SKILL.md` and `references/production.md` |
| Mistake logs (the source of section 4) | the two `db/mistakes.json` files in those skills |
| Your decisions, experiments, reviews, videos | the other files in the same `db/` folders |
| Open tasks | `PENDING.md` |
| Reference pictures of each video | `docs/snapshots/` |
| Older history (versions 2.0.0 to 3.1.0) | repository `roblox-video-master-production-skill` |

This document is a snapshot. The `db/` files are the living record: if they differ, they are right.

## 6. How the videos look (8 shots each)
**I Trained at Noon**
![Noon](snapshots/noon.jpg)
**Forty Jars**
![Forty Jars](snapshots/jars.jpg)
**Nine Mountains**
![Nine Mountains](snapshots/nine.jpg)
**Every Lie Makes You Shorter**
![Shorter](snapshots/shorter.jpg)
