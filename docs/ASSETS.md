# Assets: keep, check, restore

The register is `config/assets.json`: name, version, purpose, files, licence, who needs it, how to restore, SHA-256 of each file. `python3 tools/assets.py` checks it; it is part of the tests.

| Asset | Licence | Restore |
|---|---|---|
| Recording of Nine (ElevenLabs, "Adam - Dominant, Firm") | **open, see below** | git, or the owner's ElevenLabs history |
| Lines of Nine (FLAC) | as above | git |
| Own character voices `studio/voice/refs` | made with Qwen3-TTS, Apache 2.0, from descriptions | git, or `setup_local_voices.sh` |
| Instrument notes, crowd | MIT / Apache 2.0 | git |
| Fonts | OFL 1.1 | git, Google Fonts |
| three.js r170 | MIT | git, npm |
| Test pictures | own | git, `tests/regress.py --accept` |
| Speech model | CC-BY-4.0 (NVIDIA Parakeet) | `studio/setup.sh` downloads it and checks the checksum |

**Open question before "Nine Mountains" may earn money:** the connected ElevenLabs account was on the *free* plan on 27 Dec 2026. Speech made on that plan has no commercial licence, also not after an upgrade ([ElevenLabs help](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform)). If the recording was made there: use the video without monetisation and with the credit they ask for, or record again on a paid plan.

**Not kept anywhere in this repo:** the finished MP4s (rebuildable, except Shorter), voice files and mix of Shorter. If the owner still has that MP4, he should keep it.

## Rules
- Never overwrite or delete an asset silently. New version = new name, or a commit that says why, then `python3 tools/assets.py --accept "why"`.
- `tools/assets.py` also fails on any picture, font or sound file that is not registered.
- A new recording is committed as mp3 or flac on the day it is made, with voice, id, model, plan and date in `voices.json`.
- Backup = the private repo **and** the release ZIP on the owner's own disk.
