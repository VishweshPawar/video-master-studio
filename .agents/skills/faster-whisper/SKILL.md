---
name: "faster-whisper"
description: "Turn speech in a video or audio file into text with word timing, free on CPU. Use for transcripts, captions and studying a video's script and pacing."
---

# faster-whisper

Source: github.com/SYSTRAN/faster-whisper (MIT), version 1.2.1.

## In this repository
`bash setup.sh` installs it. Words with times (`FILE.json`) and captions (`FILE.srt`):
```
tools/venv/bin/python tools/transcribe.py FILE
```
Add `--model medium` for Hindi or noisy audio. Names and rare words come out wrong now and then: compare with the script.

## Somewhere else
```
python3 -m venv /tmp/fw && /tmp/fw/bin/pip install -q faster-whisper==1.2.1 "av<18"
```
Keep "av<18": newer av breaks audio loading.

## In your own code
```
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = m.transcribe("video.mp4", word_timestamps=True)
for s in segments:
    print(s.start, s.end, s.text)
```
Use "small" by default and "medium" for Hindi or noisy audio.
