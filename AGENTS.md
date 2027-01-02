# Video Master Studio

Makes and improves YouTube videos. The owner is not a programmer: **explain everything in short, simple words, no jargon,** and never ask him to edit code.

## Which skill (all in `.agents/skills/`, read `SKILL.md` first; these copies win over installed ones)
- **Any video job:** `video-master`. It decides quality, story, what to fix, and what was learned.
- **Roblox-style video:** also `roblox-short-studio`, the maker. Its engine is in `studio/`.
- **Words with times from audio, captions:** `faster-whisper`.
- **Writing or changing code:** `ponytail`, always. **Looking for something in the code of this repository:** `graphify`, instead of reading many files.

## Installing ("install this", "set this up", first time on a computer)
1. **Before installing,** tell him in simple words, from `INSTALL.md`: what this repository is and how it works, which skills and programs get installed, which are essential and which are optional, what his computer needs, how long it takes.
2. `bash setup.sh`, then `bash tests/run_all.sh`.
3. Tell him what works, what is missing and what he has to do himself (accounts, passwords).

## Before every video, every time
Before any video is generated, a test too, settle these and wait for his answer. An earlier answer counts only for that video.
1. **Audio, always ask:** "Will you give me the audio, or should I make it?" He gives it: ask for the file, the script and who says which line. You make it: list the methods in `.agents/skills/roblox-short-studio/references/voices.md`, and with Qwen3-TTS tell him about the wait first.
2. **Fast or normal mode:**
   - **In the cloud (online): fast mode, do not ask.** The engine chooses it by itself; the last line of the render says which mode was used. "Not installed": run `bash setup.sh`.
   - **On his own computer (offline): ask,** together with question 1, and tell him the expected time for both. Fast: about four times quicker, pictures almost the same. Normal: the approved pictures. Fast: `STUDIO_FAST=1` in front of the render command. Until he has compared both, remind him in one line that he wanted to.

Cloud or not: `echo $CLAUDE_CODE_REMOTE` says `true` in the Claude cloud. Only the Roblox engine has the two modes.

## Rules
- Story before pictures. Three pitches, he picks, then build.
- Fix only major faults a normal viewer notices (P0, P1). One review, one round of fixes, one final render. Deliver one video file, in the best quality.
- **A test video is never longer than 30 seconds.** Long renders: tell him the expected time first.
- His audio: fit the pictures to it. Qwen3-TTS: keep trying until it is done.
- He asks for a similar script: give the script **and its number of characters** (letters, not actors), counted with a tool, every time.
- With every finished video: a short, catchy title, a description and tags, researched from what works in the niche now, saved in `videos/NAME/youtube.md`. No voice credit in them.
- No paid generation, new tool or download from GitHub without his yes.
- Never change `config/approved.json`, `tests/baseline` or an asset by hand: `quality_lock.py`, `tests/regress.py --accept`, `tools/assets.py --accept`.
- **Work must end up in `main`,** or new chats never see it. `learn.py start` lists what is not there. When a video, lesson or rule is done, ask him once whether to put it into `main`.
- Never put a video file in Git. For reference: `python3 tools/snapshots.py NAME` (one picture sheet in `docs/snapshots/`), with every finished video.
- Every lesson goes into `db/` with `python3 .agents/skills/video-master/tools/learn.py`, then commit. Nothing important stays only in the chat or in one app's memory.
- Save tokens: open only the files the step needs, look things up instead of reading whole folders, one agent plus one reviewer.
- He asks what is left to do, or a video is finished: remind him of `PENDING.md` in one line.
- After changing a skill, a tool or the engine: `bash tests/run_all.sh` must say ALL TESTS PASS.
- Say planned, built, tested or verified, whichever is true.
- **Universal Viral Storytelling prompt (Vishwesh 2027-01-02, v imp):** There is a standing prompt — the Universal Viral Storytelling, Hook & Scriptwriting Engine. Complete original: `.agents/skills/universal-viral-storytelling/PROMPT.md`, raw source transcript: `.agents/skills/universal-viral-storytelling/RAW-PROMPT.md` (also `video-master/references/universal-viral-storytelling-prompt.md`); skill: `.agents/skills/universal-viral-storytelling/SKILL.md`; operational gates: `.agents/skills/universal-viral-storytelling/ENGINE.md` / `video-master/references/universal-viral-storytelling-engine.md`. Follow it for every topic, hook and script in every niche/format: audience brief (one message + named emotion), format intelligence with route declared, 10 hooks generated (top 3 + recommended presented), dopamine chain + loop ledger, BORE, visual-first beats, 15-category script gate (average ≥8.0, hook/question/payoff ≥8.0, none <7.0; below gate rewrite + second critique). Do not start scripting without it.
- **Explain-the-context rule (Vishwesh 2027-01-02, v imp, standing, all videos):** whenever a video mentions an event, expo, launch, technology or industry-specific term the average viewer may not know, explain it briefly in simple language — what it is, when and where it happens, why it matters to buyers. Never assume viewers know the context. One idea at a time, no overload/jargon. Example: Bharat Mobility Expo = India's big auto show, Bharat Mandapam, New Delhi, 4–9 Feb 2027, why waiting matters; gloss ex-showroom/variant/invoice/resale/EV in plain words. Full text in `video-master`, `automotive-content-intelligence` and `universal-viral-storytelling` skills.
- **Background music rule (Vishwesh 2027-01-02, standing, all videos):** background music/bed/SFX very low, narrator clearly audible and dominant at all times; no chime/Christmas-bell-like bright tones (pure sine ticks/pops/risers banned); bed roughly −26 to −30 dB below active-voice RMS, ducked under voice, sparse soft SFX only; never raise bed brightness/level to chase HF/stereo QC proxies — HF WARN acceptable, buried narrator is not.
