# Changelog

## 4.5.0 (2 Jan 2027): Explain-the-context + background music rules
- **Explain-the-context rule (Vishwesh, 2027-01-02, standing, all videos):** any event/expo/launch/technology/industry term the average viewer may not know is explained briefly in simple language — what it is, when and where, why it matters to buyers; never assume context; one idea at a time, no overload/jargon. Worked example: Bharat Mobility Expo (Bharat Mandapam, New Delhi, 4–9 Feb 2027) + ex-showroom/variant/invoice/resale/EV glosses in the Jan-hike-vs-Expo video (posted 2027-01-02, reviewer 8.2/10).
- **Background music rule (Vishwesh, 2027-01-02, standing, all videos):** bed/SFX very low, narrator dominant; no chime/Christmas-bell tones (pure sine ticks/pops/risers banned; measured root cause ~1900 Hz sine tick ~26× + music-box bed + ~50 SFX); bed −26 to −30 dB below active-voice RMS, ducked, sparse soft SFX (verified −28.6 dB); HF/stereo proxies never chased.
- Added to `video-master`, `automotive-content-intelligence` and `universal-viral-storytelling` skills (SKILL.md + ENGINE.md + engine reference), `AGENTS.md` and `README.md`.

## 4.4.0 (2 Jan 2027): Universal Viral Storytelling Engine
- Standing prompt added: Universal Viral Storytelling, Hook & Scriptwriting Engine (Vishwesh, 2027-01-02). Complete original prompt at `.agents/skills/universal-viral-storytelling/PROMPT.md`, skill at `.agents/skills/universal-viral-storytelling/SKILL.md`, operational gates at `.agents/skills/universal-viral-storytelling/ENGINE.md` and `video-master/references/universal-viral-storytelling-engine.md`.
- `video-master`, `automotive-content-intelligence` and `outlier-engine` skills updated with the engine gates (audience brief, format intelligence, 10-hook engineering, dopamine chain + loop ledger, BORE, visual-first beats, 15-category script gate).
- `AGENTS.md` and `README.md` instruct every AI in this repository that the prompt exists and must be followed before scripting.

## 4.3.0 (30 Dec 2026): nothing gets left behind
- "I Trained at Noon" is in `main`: the livelier speed (approved settings 3.1.0), its lessons and the character count rule.
- The story pitch test (one of three, counted) is in `main`.
- `learn.py start` lists work on GitHub that is not in `main`.
- Picture sheets of each video in `docs/snapshots/` (`tools/snapshots.py`). Video files stay out of Git.
- Tests now also check Forty Jars and Noon (shots, mouths, bodies).
- `docs/HANDOFF-ROBLOX.md`: every past mistake and what guards against it.

## 4.2.0 (29 Dec 2026): fast mode is the standard in the cloud
- The engine uses fast mode by itself in the Claude cloud. On the owner's computer Claude asks: fast or normal. The audio question stays everywhere.

## 4.1.0 (29 Dec 2026): two questions before every video
- Claude asks each time: his audio or generated audio, and fast or normal mode.
- `setup.sh` always installs fast mode. Fast and normal pieces are never mixed in one video.

## 4.0.0 (29 Dec 2026): Video Master Studio
A new repository made from `roblox-video-master-production-skill` (with its rules of 28 Dec) and the storytelling skill 1.6.0 of `yt-skills-library`. Both old repositories are unchanged.
- **One master skill for every kind of video:** `video-master` = youtube-quality + unified-storytelling-skill, contradictions removed: who picks the idea, pace, scores, number of rounds, moderate faults.
- Skills in `.agents/skills`, rules in `AGENTS.md`, so that other AI apps can use them too (not tested).
- `setup.sh` installs and checks everything; `INSTALL.md` explains it in plain English; `PENDING.md` keeps the open tasks.
- Built in: ponytail, graphify, faster-whisper with `tools/transcribe.py`.
- Qwen3-TTS keeps trying until it is done and continues where it stopped (`hf_clone.py --batch`).
- Clothing prints ("MAYOR", "PIZZA") stay readable in new browsers. Optional fast drawing with `STUDIO_FAST=1`.
- Starting rules for producing long videos (not proven).
- Not taken over: other creators' transcripts and frames, old audit reports.

## 3.1.0 (27 Dec 2026): choice of voice method
- The owner is asked before each video which voice method to use (`references/voices.md`).
- New: `studio/voice/hf_clone.py`, new lines in the Dad and Grandma voices on Hugging Face.

## 3.0.0 (27 Dec 2026): one production system
**New**
- `youtube-quality` is universal and lives in the repo; `roblox-short-studio` replaces `roblox-story-master` and the old studio skill.
- Priorities P0 to P3 with five questions and a stop rule; the same levels in every checker.
- Physical continuity check (`studio/direct/continuity.mjs`): passing through, floating, sinking, leaps, vanishing, unseen speakers. Wanted contact is written down.
- Pace tool (`studio/voice/pace.py`), default 1.25 x normal over the whole video. ElevenLabs workflow with a casting sheet and one text per speaker.
- Sync policy: real disconnection counts, mouth shapes hardly. A soundtrack that is late as a whole is one finding with the right level.
- Benchmark episode, regression tests, planted faults, quality lock with rollback, asset register, release script.
- Databases for mistakes, experiments, research, decisions, reviews, productions; `learn.py`.
- Only changed pieces of a video are rendered again.
- After the independent review (round 1): speakers with hidden faces, frozen pictures, wrong size and checks that did not run are found; the lock and the picture baseline need the owner for everything that is not clearly stricter; contact is only allowed with a reason; pace tags stand in the text for ElevenLabs; an unzipped copy works without GitHub; unregistered recordings are reported.
- After round 2: the pace step can no longer lengthen a pause (`tests/test_pace.py`).
- Setup fills the compiled-code store of the voice tools itself and repairs a damaged one (a fresh install could crash).

**Changed**
- Setup without huggingface.co, 0.6 GB. `setup_lean.sh` is now `setup.sh`, `voice/setup.sh` is `voice/setup_local_voices.sh`.
- One scorecard: 7 weighted parts, 100 points, floors for P0 and story.

**Retired** "Calm, 2.5 words a second" · "everything within one frame" as a blocker · 12 dimensions and 10 scales · `LEARNINGS.md`, `ledger.json`, `reviews.md`, `rubric.md` (content is in `db/`, `checks.md`, `scorecard.md`).

**Settings of 3.0.0** were written together with their checks before this release (also the three limits for turned faces). From here on they change only through `quality_lock.py`.

**Unchanged** the pictures: 10 of 10 test stills are byte-identical to 2.0.0.

Older versions of the story skill: `.agents/skills/roblox-short-studio/CHANGELOG.md`.
