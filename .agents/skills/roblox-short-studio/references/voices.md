# Which voice method

| # | Method | State (29 Dec 2026) |
|---|---|---|
| **1** | **The owner supplies the audio** (ElevenLabs), one file for the whole video or one per character: `elevenlabs.md` | used for two finished videos |
| 2 | Qwen3-TTS on Hugging Face, stored voices Dad and Grandma: below | when you make the audio; free, waits in a queue, some runs were refused |
| 3 | Qwen3-TTS on this computer: `studio/voice/setup_local_voices.sh`, 8 GB | rejected twice as a final voice: timing tests only |
| 4 | Others (Chatterbox, VoxCPM2, Kokoro) | not tested, `PENDING.md` |

**Ask before every video:** "Will you give me the audio, or should I make it?" He gives it: method 1. You make it: list the methods and let him choose. The chosen one fails: say so and ask, never switch silently.

With his audio also ask for the script and who says which line. Check that the plan it was made on allows videos that earn money.

## Qwen3-TTS: persistent until it is done
**Tell him first, in these words or simpler:** "This is free, but it waits in line for a graphics card. It can take 30 minutes to an hour, sometimes longer. I keep trying until it is finished and tell you when something changes."

1. Split the script into lines, a few sentences each, and save them as `lines.json`: `[{"id": "L01", "voice": "dad", "text": "..."}]`
2. Run it **in the background**: `python3 studio/voice/hf_clone.py --batch lines.json studio/voice/takes_NAME --hours 2`
3. Finished lines are kept. The same command again makes only the missing ones.

| It ends with | Meaning | You do |
|---|---|---|
| 0 | all lines there | check the words, let him listen, **his yes before pictures** |
| 3 | the free daily allowance is used up | waiting an hour does not help. Say how many lines are done and when it resets, schedule the same command for then (no scheduler in this app: ask him to say "continue" after that time) |
| 4 | still busy when the hours were over | run the same command again, tell him |
| 1 | refused, wrong voice name or broken answer | tell him the message and what he can do: a new read token, or method 1 |

- Needs the host `qwen-qwen3-tts.hf.space`. With a free Hugging Face account: a **read** token, saved as a network secret for that host (cloud) or in `HF_TOKEN` (own computer). Never in the chat or a file.
- Free account: about 5 minutes of graphics card a day ([docs](https://huggingface.co/docs/hub/en/spaces-zerogpu)). How much speech that gives was not measured. A long video can take days: recommend method 1 for it.
- Takes used in a video: save as mp3 or flac, register in `config/assets.json`, then `tools/assets.py --accept`.

## Rights
Qwen3-TTS is Apache 2.0 and the two stored voices are synthetic. ElevenLabs free-plan audio may not earn money (`elevenlabs.md`). Never the voice of a real person without a written yes.
