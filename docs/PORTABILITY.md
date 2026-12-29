# Other AI apps, accounts, machines and models

## Another AI app
**Prepared, not tested.** So far only Claude Code was used.

The skills are plain `SKILL.md` folders in `.agents/skills/`, the rules are in `AGENTS.md`, the lessons in `db/` files. Nothing depends on Claude alone.

| App | How |
|---|---|
| Claude Code | reads `CLAUDE.md` (points to `AGENTS.md`) and `.claude/skills` (a link to `.agents/skills`) |
| Antigravity | its documentation names `.agents/skills/` for skills in a project |
| OpenCode, Hermes, others | open this folder. If the app does not offer the skills by itself, say: "Read AGENTS.md and follow it." |

The app must be able to run commands and read files, and its model should be able to look at pictures. First job: `bash setup.sh`, `bash tests/run_all.sh`, then one test of 30 seconds or less, compared with a video made in Claude Code.

## What depends on what

| Part | Where | Depends on |
|---|---|---|
| Engine (deterministic, no AI) | `studio/` | Node, Chromium, FFmpeg, Python |
| Knowledge | `.agents/skills/`: text and JSON | nothing |
| Settings | `config/approved.json` | nothing |
| Tests | `tests/`, `studio/episodes/bench` | engine |
| Assets | `config/assets.json` lists them | git |
| Outside services | the voice: the owner's own audio (ElevenLabs), or Qwen3-TTS on Hugging Face. Nothing else is needed to make a video | an account |

**Everything that can be computed is a program with a pass or fail.** The model writes stories, plans shots, looks at pictures, judges. So another model changes the taste, not the machinery.

## Another Claude account
1. Private repo: connect the same GitHub account, or invite the other one. Without GitHub: upload the release ZIP to the chat.
2. "Unzip / clone it and follow AGENTS.md." Unzipped copy: `git init -b main && git add -A && git commit -m start`, so that lessons can be saved. **A cloud machine is deleted after the session.** Without GitHub, the last step of every session is: commit, `bash tools/package.sh`, send the owner the new ZIP. Otherwise recordings and lessons are lost.
3. The two skill ZIPs from `tools/package.sh` can be uploaded to the account if the skills shall be offered in every chat. They are the text only: the engine stays in the repo.
4. Old versions in the account (`roblox-story-master`, `roblox-short-studio`, `youtube-quality`, `unified-storytelling-skill`): remove or switch off, otherwise two versions answer.

## Another model
| Task | Needs | If the model cannot |
|---|---|---|
| Run the pipeline, read reports | shell, files | not usable |
| Write `story.json`, `build_shots` | good writing, long exact JSON, some code | start from `studio/episodes/bench` and change it |
| Look at stills | image input | the checks still find passing-through, framing, sync; a person must look at faces and meaning |
| Independent review | a second, fresh session | start a new chat with `reviewer.md` |
| Hear | no model used here can | the owner listens |

Smaller or unknown model: work through the numbered steps, one gate at a time, and let it make the benchmark episode first. Compare its review with an old one (`db/reviews.json`).

## Must not travel
Transcripts and frames of other creators stay in the old repository `roblox-video-master-production-skill` and never come here. Before this repo could ever become public: check the rights in `ASSETS.md`.
