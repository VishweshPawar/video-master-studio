# Channel Voice Identity — V4 "Friday" (LOCKED)

Locked by Vishwesh on 2026-12-31 21:01 IST after the labelled voice test.
**This is the default voice and the identity of the car channel. Use it in ALL future videos of this channel unless Vishwesh explicitly changes it. Do not ask which voice to use for car videos anymore.**

## The voice
- Test label: **V4 — Friday** (female version, as Vishwesh calls it)
- Voice name: **Pointed Quill** — Friday's (Muse's) own speaking voice
- Voice ID: `avocado_v2:vd2_crisp_reed`
- Engine: Muse built-in speech synthesis (`/opt/hatch/bin/tts` in Muse; Friday's generated voice)
- Language setting: Hindi (`--language hi`) — this is what makes Hinglish scripts sound natural
- Voice setting: `--voice default` (Friday's speaking voice) or explicitly `--voice avocado_v2:vd2_crisp_reed`
- Speed: 100 (default). Do not speed up/slow down without Vishwesh's say-so.
- Why this voice: Vishwesh judged every local voice (Kokoro, Voicebox/Kokoro, OmniVoice samples) AI/robotic. Quality bar = Claude's default human-like voice. V4 cleared it; V1/V2/V3/V5 did not win.

## Exact generation recipe (Muse / Friday)
Script in natural Hinglish, Hindi words in Devanagari, common English automotive terms in Latin script (mileage, showroom, brochure, service cost, resale, value for money). Numbers/abbreviations written as they should sound. One render per script, not line by line.

```bash
/opt/hatch/bin/tts speak --language hi --voice default --speed 100 \
  --output voiceover.mp3 --text-stdin < script.txt
```

Verify the returned `voice` field equals `avocado_v2:vd2_crisp_reed`. If a different voice was substituted, regenerate — do not ship a different voice as the channel voice.

## Audio finishing
- Loudness-normalise voiceover to **-16 LUFS, true peak -1.5 dB** (ffmpeg `loudnorm=I=-16:TP=-1.5:LRA=11`, resample 48000) before mixing. This was the level used in the final test renders.
- Keep narration intelligible over music/SFX; no clipping.
- Reviewer agent reviews voice quality on every video (naturalness, expression, pronunciation, pace, pauses, sync, loudness); flaws go to the self-learning db.

## Reference sample (identity anchor)
- `channel-voice-reference.mp3.b64` in this folder = base64 of the exact V4 test audio Vishwesh approved (26.3s). Decode: `base64 -d channel-voice-reference.mp3.b64 > channel-voice-reference.mp3` (Windows PowerShell: `[IO.File]::WriteAllBytes('channel-voice-reference.mp3',[Convert]::FromBase64String((Get-Content channel-voice-reference.mp3.b64 -Raw)))`).
- Reference script (exact words of the sample):
  "रुको! Showroom वाला mileage और असली mileage, दोनों एक नहीं होते। Company जो number बताती है, वो test conditions में आता है। लेकिन traffic, AC और आपकी driving style, सब कुछ बदल देते हैं। इसलिए car लेते समय सिर्फ brochure मत देखो। Real-world mileage, service cost और resale, ये तीनों check करो। तभी पता चलेगा, car सच में value for money है या नहीं।"
- Local originals: `~/workspace/goals/car-comparison-youtube-channel-launch/files/voice-test/V4-friday.mp3` and labelled video `V4-friday-v3.mp4` (normalised).

## Using this voice on a new PC — read this first
Honest limit: **Pointed Quill is Muse's built-in voice, not a downloadable model.** There is no installer/weights file for it. Routes, best first:
1. **Muse (recommended, exact voice):** install/open Muse, sign in with Vishwesh's account, ensure Friday's speaking voice is Pointed Quill, then generate with the recipe above (ask Friday, or use the tts command where available). This reproduces the channel voice exactly.
2. **Local clone fallback (approximate, only if Muse is unavailable):** decode the reference MP3 and use it as the reference audio + reference script above in a voice-cloning tool (e.g. OmniVoice `ref_audio`+`ref_text`, Voicebox cloned profile, Chatterbox Multilingual). Expect close-but-not-identical; Vishwesh must approve the clone before it is used on the channel. Note OmniVoice weights are CC-BY-NC (non-commercial only); check each tool's licence before monetised use.
3. Never substitute Kokoro/Voicebox-preset/OmniVoice-design voices silently — Vishwesh already rejected them as robotic.

## Test record (2026-12-31)
Same Hinglish script, labelled 9:16 videos, loudness-normalised -16 LUFS:
V1 Kokoro hm_omega · V2 Voicebox (Kokoro engine) · V3 OmniVoice voice-design · **V4 Friday/Pointed Quill — WINNER** · V5 Friday warm Hindi alternate.
Reviewer gate: V1/V2/V5 pass, V3 pass with note, V4 waveform-visual flag resolved (loudness was fine).
Logged in automotive_content self-learning db: experiment AX02, mistake AM01, decision on lock.
