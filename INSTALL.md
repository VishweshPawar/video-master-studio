# Setting it up on a new computer

Written for people who do not program. **Shortest way:** do steps 1 and 2, open Claude Code in the folder and say *"Install this. Explain it in simple words first."* It does the rest.

**No computer at hand?** Use Claude Code on the web, choose this repository and start. The basic programs are there already.

## What this is
A folder with skills (instructions Claude follows) and tools (programs that make the video). The **brain** plans, writes, checks and learns. The **maker** draws the Roblox-style video and puts in the sound. You give the idea, the audio and your opinion.

## What gets installed

| Skill | What it does for you | Needed? |
|---|---|---|
| video-master | ideas, hooks, stories, scripts, quality checks, learning from mistakes | **Essential** |
| roblox-short-studio | makes the Roblox-style videos | **Essential** for Roblox |
| faster-whisper | finds when each word is spoken, for captions and scenes | **Essential** |
| ponytail | shorter, simpler code, fewer tokens | Recommended |
| graphify | finds things without reading everything, fewer tokens | Recommended |
| Qwen3-TTS voice | free voice, made online; you may wait in a queue | Optional |

## What your computer needs

| Thing | Why | Needed? | Who installs it |
|---|---|---|---|
| Windows with WSL (Ubuntu), or Linux | the tools run on Linux | **Essential** | you, step 1 |
| Claude Code and a paid Claude plan | does the work | **Essential** (or another app, below) | you, step 3 |
| GitHub account | this folder is private | **Essential** | you |
| Git, Python, FFmpeg, Node.js 22 | download, sound, video, engine | **Essential** | the setup step |
| Playwright with Chromium | draws the pictures | **Essential** | the setup step |
| ElevenLabs account, paid plan | your own audio. The free plan does not allow videos that earn money | Optional | you |
| Hugging Face account | free Qwen3-TTS voice | Optional | you |
| Blender, a graphics card | not needed | No | - |

**How strong?** 4 processor cores, 16 GB memory and 20 GB free space are good. A weaker computer may still work, only slower.

**How long does the final video take?** Rough numbers for 4 cores, worked out from short tests:

| | 1-minute Short | 10-minute video |
|---|---|---|
| Claude on the web (cloud) | 15 to 20 minutes | about 3 hours |
| Your computer, normal mode | about 1.5 hours | about 15 hours |
| Your computer, fast mode | about 25 minutes | about 4 hours |

In the cloud, Claude uses fast mode by itself. On your own computer it asks you before every video: fast or normal? Fast pictures look almost the same as normal ones.

## Step 1: Linux inside Windows (skip it on Linux)
1. Click Start, type **PowerShell**, right-click it, choose **Run as administrator**.
2. Type `wsl --install` and press Enter. Restart the computer when it asks.
3. Open **Ubuntu** from the Start menu. Choose a name and a password. While you type the password nothing appears: that is normal.

Everything below is typed into this Ubuntu window.

## Step 2: Get the folder
Paste these lines one after the other:
```
sudo apt update && sudo apt install -y git gh
gh auth login
gh repo clone VishweshPawar/video-master-studio
cd video-master-studio
```
`gh auth login` asks a few questions: choose **GitHub.com**, **HTTPS**, **Yes**, **Login with a web browser**.

## Step 3: Claude Code
```
curl -fsSL https://claude.ai/install.sh | bash
```
Close the Ubuntu window, open it again, then:
```
cd video-master-studio
claude
```
Sign in when it asks.

## Step 4: The one setup step
Say *"Install this. Explain it in simple words first."* Or type it yourself:
```
bash setup.sh
bash tests/run_all.sh
```
The first takes about 5 to 15 minutes, depending on your internet, and must end with **READY**. The second takes about 2 to 6 minutes and must end with **ALL TESTS PASS**.

## Step 5: Your accounts
Passwords and keys are never in this folder, so sign in again on each computer.
- **ElevenLabs:** make the audio in their app, put the file into this folder, tell Claude its name.
- **Hugging Face (optional):** make a *read* token on huggingface.co, then type `export HF_TOKEN=` followed by the token before you start `claude`. Never paste a token into the chat.
- **vidIQ and other connections:** connect them in your Claude settings.

## Something went wrong?
Type `bash setup.sh --check` and show Claude the list. More help: `docs/REBUILD.md`.

## Another app instead of Claude Code
The skills are ordinary text in a folder other apps use too, so Antigravity, OpenCode, Hermes and similar apps can read them. **Not tested yet.** The quality depends on the AI model inside the app. How: `docs/PORTABILITY.md`.

## What was really tested (29 December 2026)
- **Tested:** setup and all tests in a Claude cloud computer, and on a completely empty Ubuntu 24.04, the same Linux that Windows gives you in step 1.
- **Not tested:** a real Windows computer with WSL, a Mac, other AI apps, a finished long video.
