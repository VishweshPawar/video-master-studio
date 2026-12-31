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

---

# Detailed voice profile & clone/recreate specification (added 2026-12-31)

Measured from the approved reference audio `V4-friday.mp3` (26.28s, mono, 24 kHz, 128 kbps MP3) with librosa pYIN pitch tracking. These are measurements of that sample, not marketing claims — use them as clone targets and QC ranges.

## Identity & character
- Perceived gender/age: female, young-to-mid adult (Vishwesh: "V4 Friday female version").
- Persona: friendly, confident, crisp Indian automotive creator talking to a friend — not a newsreader, not an announcer, not overly sweet, not salesy.
- Energy: medium-high, upbeat and clear; hook word ("रुको!") delivered with a punchy stop, then conversational flow.
- Emotion: engaged/curious, mild emphasis on contrasts (showroom vs असली), warm verdict at the end. No shouting, no whispering, no dramatic acting.
- Accent/language: Hindi-first Hinglish. Hindi in Devanagari pronounced naturally; English automotive terms (showroom, mileage, company, number, test conditions, traffic, AC, driving style, car, brochure, real-world, service cost, resale, check, value for money) pronounced as educated Indians say them, blended into Hindi sentence rhythm — not American-accented islands.

## Pitch (fundamental frequency, measured)
- Median F0: **247 Hz** · Mean: 265 Hz · Std dev: 78 Hz
- Typical range (10th–90th percentile): **181–381 Hz**
- Full measured extremes: 131–539 Hz (brief emphasis peaks; do not target extremes as sustained pitch)
- Musical sense: median ≈ B3; most speech sits roughly F3–F#4, peaks toward C#5 on emphasis.
- Intonation: lively, human pitch movement (wide F0 variance is a key reason it does not sound robotic). Questions/contrasts rise; verdicts settle downward. Clone target: median 230–265 Hz, p10 ≥170 Hz, p90 ≤400 Hz, std ≥55 Hz. A flat clone (std <35 Hz) will sound robotic — reject.

## Pace, rhythm, pauses (measured)
- Script: 64 words in 26.28s = **2.44 words/sec, ~146 words/min** gross pace.
- Sentence length: short (5–13 words). One idea per sentence.
- Pauses >150ms: 12 in the sample. Pattern: ~0.45–0.60s after hook/exclamation and full stops at major turns; ~0.28–0.45s at commas/lists; ~0.17s micro-pauses inside phrases.
- Punctuation behaviour (how to write scripts so this voice performs correctly):
  - `!` after a 1–2 word hook = hard stop + ~0.5s pause, pitch spike on the hook word.
  - `।` (Devanagari danda) or `.` = full sentence pause 0.4–0.6s, pitch falls before it, resets after.
  - `,` = short breath pause 0.25–0.45s, pitch stays suspended (list/contrast rhythm).
  - No punctuation = run-on; avoid. Never use `...`, ALL CAPS, emojis, or stage directions in the spoken script.
  - Write numbers/abbreviations as spoken (e.g. "AC" stays AC; prices/mileage figures spelled for Hindi reading when needed).

## Tone / timbre (measured + perceptual)
- Bright, clear, crisp (spectral centroid median ≈ 1,893 Hz) — present upper harmonics, intelligible on phone speakers.
- Clean, close-mic studio sound: no room reverb, no background noise, no breathiness excess, no nasal honk, no lisp.
- Raw level: RMS −22.4 dBFS, peak −4.2 dBFS; finished videos normalise to **−16 LUFS, true peak −1.5 dB**.
- Do not add reverb/echo/robot effects. Light compression only if needed to hit loudness; keep natural dynamics.

## Script rules that make this voice sound human
1. Natural Hinglish: simple Hindi sentences, familiar English auto terms in Latin script.
2. Short sentences, varied length; hook in first 3 seconds.
3. Contrast pairs and lists with commas drive the expressive rhythm.
4. Humanisation audit before synthesis: read aloud mentally; remove textbook Hindi, filler, repetition.
5. One render per script (not line-by-line) so prosody flows across sentences. For long scripts, chunk at paragraph boundaries only, same voice/settings, then loudness-match chunks.

## Recreate exactly (Muse — the only exact route)
```bash
/opt/hatch/bin/tts speak --language hi --voice default --speed 100 \
  --output voiceover.mp3 --text-stdin < script.txt
# verify returned voice == avocado_v2:vd2_crisp_reed, then:
ffmpeg -i voiceover.mp3 -af loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000 voiceover-final.wav
```
Settings that must not drift: voice Pointed Quill (`avocado_v2:vd2_crisp_reed`), language `hi`, speed 100. Changing language to `en` or speed changes the identity — do not.

## Clone locally (approximate fallback — Vishwesh approval required)
Use only if Muse is unavailable. Inputs in this folder: `channel-voice-reference.mp3.b64` (decode to MP3) + reference script above.
- OmniVoice: `model.generate(text=..., language='Hindi', ref_audio='channel-voice-reference.mp3', ref_text=<reference script>)`. Weights CC-BY-NC — non-commercial only.
- Voicebox: create cloned profile, upload reference MP3 + reference text, engine Chatterbox Multilingual or OmniVoice; generate language `hi`.
- Chatterbox Multilingual: audio prompt = reference MP3, language Hindi.
- Clone QC gate (all must pass, then Vishwesh listens): median F0 230–265 Hz; F0 std ≥55 Hz; pace 135–155 wpm; sentence pauses 0.4–0.6s; Hindi/English term pronunciation natural; no robotic flatness, artifacts, or accent drift; loudness −16 LUFS. Measure with librosa pYIN as done here. A clone that fails is not the channel voice — regenerate or return to Muse route.
- Consent/licence: reference is an AI voice generated for Vishwesh's channel; cloning it for this channel is Vishwesh's instruction. Check each cloning tool's licence before monetised use.

## Approved sample video
`channel-voice-sample.mp4.b64` in this folder = base64 of the labelled V4 test video Vishwesh approved (540×960 compressed copy; original 1080×1920 `V4-friday-v3.mp4`). Decode: `base64 -d channel-voice-sample.mp4.b64 > channel-voice-sample.mp4`. Audio-only reference: `channel-voice-reference.mp3.b64`.
