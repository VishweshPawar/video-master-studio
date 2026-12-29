# How Video Master Studio works

In plain words. Written 29 December 2026. If this page and a skill disagree, the skill is right.

## What it is
A small video team in one folder. The **brain** thinks and judges, the **maker** builds the video, and checks catch mistakes.

## The skills
| Skill | Its job |
|---|---|
| `video-master` | The brain: ideas, hooks, stories, scripts, quality rules, scoring, learning |
| `roblox-short-studio` | The maker: characters, places, camera, voice, sound, the final Roblox-style video |
| `faster-whisper` | Finds when each word is spoken, for captions and timing |
| `ponytail` | Keeps any code short and simple |
| `graphify` | Finds things in the folder without reading everything |

No plugins are needed. You sign in to your own accounts yourself (see [INSTALL.md](../INSTALL.md)).

## Where the YouTube quality skill went
It was not removed. It has a new name and was joined with the storytelling skill:

`youtube-quality` + `unified-storytelling-skill` = **`video-master`**

Both were built in your own repositories. They were joined because some of their rules disagreed (who picks the idea, pace, scores, number of fix rounds, moderate faults).

**What `youtube-quality` did** (and `video-master` still does): decides what is good, what to fix and what to leave, and remembers lessons. It does not make videos.

| Topic | Old `youtube-quality` | New `video-master` |
|---|---|---|
| Moderate faults | Fixed if cheap | Left, and you are told |
| Types of video | General rules | Separate guides: fiction, education, documentary and others |
| Story and script help | Shorter | Much fuller: hooks, rewriting, natural-sounding speech |
| Fixing pictures and sound | Stop when a round brings no visible gain | One review, one round of fixes |

If an old copy (`youtube-quality` or `unified-storytelling-skill`) is still switched on in your Claude settings, turn it off.

## The way of a video
| # | What happens | Your part |
|---|---|---|
| 0 | Recalls past mistakes and your decisions | Say what video you want |
| 1 | Researches, for a true topic or a new area | |
| 2 | Three ideas | Pick one |
| 3 | Hook and script, criticised and rewritten (up to 3 rounds) | Approve the script |
| 4 | Asks about audio (and fast or normal on your own computer) | Answer |
| 5 | Characters, places and voices, with samples | Listen and check |
| 6 | Shot plan and sound | |
| 7 | Full video, then a second Claude reviews it | |
| 8 | Big faults are fixed | |
| 9 | Video, title, description, tags | Upload |
| 10 | Lessons are saved | Share YouTube numbers after 2 and 7 days |

## How quality is protected
1. **Four checkpoints:** story and script; characters and scenes; first full video; final file.
2. **A score out of 10:** story and hook 20%, characters and visuals 20%, camera 15%, movement 15%, voice and sound 15%, editing and timing 10%, technical 5%. Target 8.0. A story under 7 goes back to the script. A critical fault blocks release.
3. **Faults are ranked:** critical (must fix), high (fix before release), moderate (left, you are told), tiny (ignored).
4. **A separate reviewer** that did not make the video judges it.
5. **Automatic checks:** bodies passing through things, timing, mouths, broken files, unwanted picture changes.
6. **Learning:** your feedback and each mistake are saved and read before the next job.

## What it cannot promise
- Nothing in it can hear: you judge the voices.
- It cannot predict views.
- Checks find faults, not boring stories.
- The reviewer and checkpoints are written instructions, so ask: "show me the review and score".
- Only Roblox-style Shorts are proven. No complete new video has been made with this repository yet: try 30 seconds first. Long videos are untested. It cannot yet make pictures for explainers or documentaries.

## On a new computer
**Nothing to install:** open claude.ai/code, choose `video-master-studio` and say: *"Read AGENTS.md. Explain in simple words how this works, then set it up and test it."*

**On your own Windows laptop:** do steps 1 to 3 of [INSTALL.md](../INSTALL.md), then say: *"Install this. Explain it in simple words first and guide me step by step."* A real Windows laptop has not been tried yet.

**Quality:** normal mode gives the approved pictures, fast mode is very slightly different. A laptop is mostly slower, not worse. The story depends on the Claude model: use the strongest one (Opus) for stories.

After each video say: *"Save this to GitHub, on main."*

## Your other repositories
| Repository | What it is | Use it? |
|---|---|---|
| `video-master-studio` | This one | Yes, for all new videos |
| `roblox-video-master-production-skill` | Earlier Roblox system | Backup and old research |
| `yt-skills-library` | `openmontage`, `rea-video`, `find-skills` | For editing or studying other videos |
| `open-montage-and-rea-video-skills` | Near copy of the one above | Not needed |
| `Claude-code-migration` | Backup of the old laptop | Only to recover old things |
| `cloud-clipper` | Cuts long streams into Shorts | For clipping (not tested) |
| `video-remake` | Remakes a video from a link with stock footage | For remakes (not tested) |
