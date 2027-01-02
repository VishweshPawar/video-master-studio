# Video Master Studio

One place that plans, writes, makes, checks and improves YouTube videos, and learns from every one. Private.

**New computer? Open [INSTALL.md](INSTALL.md).** It explains everything in plain English.

**How it works, its skills and quality checks:** [docs/HOW-IT-WORKS.md](docs/HOW-IT-WORKS.md).

**Roblox videos, past mistakes and how we avoid them:** [docs/HANDOFF-ROBLOX.md](docs/HANDOFF-ROBLOX.md).

## How to use it
Open the folder in Claude Code and just say what you want:
- "Give me three ideas for a Roblox Short."
- "Here is my audio and script. Make the video."
- "Is this script boring? Fix it."
- "This video got these numbers on YouTube. What do we learn?"
- "What is still pending?"

## What happens with a video
1. You get three ideas and pick one.
2. The hook, story and script are written, criticised and improved. You say yes.
3. You give the audio.
4. A test of 30 seconds or less, then the video.
5. An independent check. Big faults are fixed, tiny ones are left.
6. You get one video file, a title, a description and tags.
7. The lessons are saved for the next video.

## What it can make
| Video | State |
|---|---|
| Roblox-style Shorts, 45 to 90 seconds | **works** |
| Ideas, stories, scripts, feedback for any kind of video | **works** |
| Long Roblox videos | rules are written, first test still to do |
| Story explainers, documentaries | script yes; the tool for the pictures comes later ([PENDING.md](PENDING.md)) |

## What is inside
| Folder | What |
|---|---|
| `.agents/skills/` | the skills: `video-master` (the brain), `roblox-short-studio` (the maker), and the helpers `ponytail`, `graphify`, `faster-whisper` |
| `studio/` | the Roblox engine: 3D pictures, voice, sound |
| `videos/` | sources of finished videos |
| `config/`, `tests/`, `tools/` | approved settings, checks that nothing got worse, small helpers |
| `docs/` | [other apps and accounts](docs/PORTABILITY.md) · [problems and rebuilding](docs/REBUILD.md) · [sounds, fonts, rights](docs/ASSETS.md) · [versions, going back](docs/RELEASE.md) |
| `licenses/` | licences of other people's work used here |

## Universal Viral Storytelling prompt
There is a standing prompt every topic, hook and script here follows: the **Universal Viral Storytelling, Hook & Scriptwriting Engine** (added 2027-01-02). Complete original prompt: `.agents/skills/universal-viral-storytelling/PROMPT.md`; raw source transcript: `.agents/skills/universal-viral-storytelling/RAW-PROMPT.md`; the skill: `.agents/skills/universal-viral-storytelling/SKILL.md`; the working gates: `.agents/skills/universal-viral-storytelling/ENGINE.md`. Any AI working in this repository must read and follow it before writing hooks or scripts.
