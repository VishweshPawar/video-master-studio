# The workflow as it really ran, and what to think of it

## Order that was used
**This is history** (27 Dec 2026, versions 1 and 2 of the old skill, gates A to D). What came out of it is already in the rules. Comparison of the two videos with numbers: `docs/AUDIT.md` in the repo.

His request -> three reference videos analysed -> ten hits researched -> this skill built and reviewed -> story (checker + gate A) -> own voices (rejected) -> his ElevenLabs recording -> new world built -> shots on the real voice -> stills review (gate C) -> sound and mix -> render -> export review (gate D) -> his verdict.

## Critique
| Worked | Did not work |
|---|---|
| Real voice as the clock | Own generated voices: rejected, hours lost. Ask for his recording first |
| One maker, one fresh reviewer per gate | Story was chosen by the maker: a sample written while building the skill went straight into production |
| Picture-only review and full-size frames | Story gates were scored by an agent and passed at 8/8; he disagreed strongly |
| Own renderer: exact, free, re-renders single seconds | Every new world is new code; this is the slow part |
| Planted-fault test of a changed check | Lessons stayed in chat and in two different skills |
| Backing up to the repo | Skill still pointed to an old engine; a fresh copy could not build |

**The biggest change for next time:** spend effort on the story **before** anything is built, and let him choose it. Pictures cost the most and were already good.

## How other skills were combined
| Source | What was taken |
|---|---|
| `youtube-quality` (our older skill) | gates, one reviewer, a mistake log, honesty rules, learning routine |
| `roblox-short-studio` (our older engine) | three.js renderer, voice and sound tools, sync check, shot lint; now lives in `studio/` and was extended |
| `rea-video` (idea) and `faster-whisper` | how to break a reference down; our own `tools/analyze.py` |
| `youtube-growth` | hook families; claims checked before use |
| Firecrawl research | ten hit videos with stated evidence |
| ElevenLabs (used by him) | the acted voice |
Other skills do not need to be installed to make a video: what was taken is in this skill and in `studio/`.

## What the three reference videos taught (details: `cases.md`, `evidence.md`)
1. Cut about 4 frames **before** the line starts, so the eye is ready for the word.
2. Show the rule in the first 3 s and the exception right after; three examples, then the break.
3. A number or object that stays on screen carries the stakes without words.
4. Plant the ending's rule at least twice, once inside a joke.
5. Make it quiet 8 to 20 dB before the biggest moment.
6. Repeat a framing: same picture, same meaning; change one thing and it is felt.
7. Keep most shots still, so the few big pushes count.
8. Save the big face for one moment.
9. The last picture runs back into the first.
These are observations from three videos. Why they work is our interpretation.

## Obstacles and how they were solved
| Obstacle | Solution |
|---|---|
| Usage limit hit mid-work; agents stopped and could not be woken | work was in files; new agents got written handover notes |
| Speech model download blocked at first | later allowed; then our own analysis tool |
| Generated voices rejected | he records; a cutter splits one long file into lines |
| Recording slow, names read aloud, a doubled word | unknown words dropped, doubled word cut, 4-10 % faster, shorter pauses |
| Word times drifting | letter alignment (`align_ctc.py`) |
| Stripes on faces | A/B stills: occlusion sampling, fixed |
| Sync check false alarms | made sharper, then proven to still fail on planted faults |
| Fresh copy would not build | `setup_lean.sh`, `rebuild.sh` |
