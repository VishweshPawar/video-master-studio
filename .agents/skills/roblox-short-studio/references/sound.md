# Voice, music, effects, mix, sync

Contents: 1 Casting · 2 Direction cards · 3 Recording takes · 4 Tools · 5 Voice timeline · 6 Music · 7 Effects · 8 Mix · 9 Sync · 10 What we cannot do

**Order:** script locked, voice, voice timeline, then pictures. The real voice is the clock for everything. Guessed times are not allowed after gate 2.

## 1. Casting
- **Rights first.** Use a real person's voice only with their written yes, kept with the project. A creator's voice, an actor's voice or a child's voice from a video is never cloned. Without that yes, build a new voice from a **description**.
- Describe **energy**, never "sounds like X": age, size of the body, speed, brightness, how the sentence ends, one flaw.
  `Boy, 11, bright and a little hoarse, talks as if he must finish before somebody stops him, ends sentences upwards, swallows a laugh.`
- Narrator plus at least two other voices. They must differ in **two** of: pitch by 4 semitones or more, speed, roughness, rhythm.
- The narrator is a person in the story telling a friend, not an announcer.
- **Audition:** three voices per role say the same three lines (joke, fear, quiet truth). Choose on the quiet one. Voices that can only do loud are useless.

## 2. Direction cards
One per line. "Sad" is not a direction. A verb is.
```
line     L17
to whom  the sea, from the doorstep
wants    it to forgive her                 verb  apologises
feeling  afraid, but surer with each word  level 0.4 -> 0.7
pace     slow, then normal                 breath before "never"
stress   NEVER                             after  0.6 s of nothing
body     arms round the book, wet feet
```
- **Into the files:** verb and person go into `do`, stress into `stress`, level into `level`, the silence after into `gap_after` of `story.json`. What is not written there never reaches the voice.
- Neighbouring lines need different verbs or levels. Three equal lines in a row sound robotic, however good each one is.
- **One breath, one thought.** Full stops are where the thought ends, not where grammar wants one.
- Fast lines run into each other. Pauses belong to a decision, a shock, or the moment before a punchline.
- Robotic usually means: same speed, same gap after each line, same melody at the end of each sentence, no breath, nobody being spoken to. Check these five before blaming the tool.

## 3. Recording takes
1. Whole scenes of 2 to 4 sentences sound more natural than single words. Cut afterwards.
2. ElevenLabs: two takes of the hook, the joke and the last line, one elsewhere (credits). Free local voices: 3 to 6 versions of each important line, with different directions, not only another random seed. One of them "too much" on purpose.
3. Choose: words correct, stress on the right word, feeling clear **without the text**, fits the line before.
4. Speed: ask for "fast, chatting to a friend" and re-record. Speeding up is the last step, 1.25x at most, pitch unchanged (`tempo_max` in `config/approved.json`).
5. Trim every start and end to 20 to 40 ms. The gaps come from the timeline, not from the file.
6. Light cleaning: low cut at 80 Hz, soft compression, a little less "s", the same small room for a place. Leave breaths in, quieter.
7. Real reactions are cast too: a gasp, "mm", a laugh, a sigh. Two to six per film do more for life than any effect.
8. Have speech recognition read each file. A wrong word is a new take.

Numbers to reach (measured by `analyze.py` in `video-master`): pitch spread 4.5 semitones or more (references 5.3 to 6.2), loudness range between lines 4 dB or more. Gaps are not measured on the file: `to_studio.py` prints them, no three in a row may be equal.

## 3b. Expression tags (ElevenLabs and similar)
Text to speech that reads tags acts them out. Give the user the script with them already written in.
- Form: `[feeling, way of speaking]` in front of the words it applies to: `[whispers, amused]`, `[screaming, desperate]`, `[hoarse, freezing, stubborn]`. One or two plain words are enough.
- Change the tag when the feeling changes, also in the middle of a line: `That was never their pretty side` gets `[ashamed]` of its own.
- CAPITALS stress one word (`TEN`, `WAITING`), `...` makes a pause.
- Seen in the ElevenLabs app (27 Dec 2026): it shows the tags highlighted in the text.
- One voice per character. Speaker names typed into the text may be read aloud: put each part under its own speaker. If names were read anyway, `voice/cut_lines.py` drops words that are not in the script.
- **From the recording to the timeline, rights, casting sheet, quicker pace:** `elevenlabs.md`.
- **Keep the acting in processing.** Do not even out the differences between whisper and shout, keep breaths and laughs, speed up 1.25x at most.

## 4. Tools
ElevenLabs first (`elevenlabs.md`). A person with a signed release is better still. Local models (Qwen3-TTS, Apache 2.0; Chatterbox Turbo, MIT) are free but were rejected twice as final voices: timing tests only.
Not for videos that earn money: F5-TTS, Fish S2 weights, IndexTTS-2, Voxtral, VibeVoice (licences), and **anything made on the free ElevenLabs plan**.
**Before changing the tool:** the same five lines, files without names, he picks.

## 5. Voice timeline
| Between | Gap |
|---|---|
| lines of one thought | 0 to 0.08 s, a small overlap is fine |
| normal | 0.10 to 0.22 s |
| answer in an argument | 0 to 0.05 s, or interrupting |
| new scene | 0.25 to 0.4 s, filled by picture and sound |
| chosen pause | 0.5 to 1.2 s, three to five in the film |

Longer only if somebody visibly does something. Match the exact words to the audio **line by line** (`sound/fix_words.py` in the studio does it). A model that guesses words drifts after pauses. Look at the words beside laughs yourself.

## 6. Music
**The music has to turn when the story turns.** Reference 3 plays the same 8.59 s loop from first to last second: the note, the shock and the countdown all feel equal. Reference 2 changes by 16 dB and is almost silent before its worst moment.

Write a **sound map** before mixing:
| Part | Music | Under it |
|---|---|---|
| Hook | plays from frame one, one odd colour that belongs to this world | place sound right away |
| Rule, jokes | light, rhythmic, stops for half a beat on the best joke | |
| Complications | one more layer each time, not only louder | place gets closer |
| Before the crisis | one layer after another leaves | one lonely sound: a clock, a drip |
| Crisis | either nothing, or one low tone. Not a full orchestra | breath, hands, cloth |
| Truth | one instrument plays the small tune from the hook, slower | room |
| Payoff | the tune complete for the first time | world comes back |
| Button | cut off on the last word, so it runs into the start | |

- One small tune of 4 to 7 notes for the thing the story is about. Three times: whole, broken, whole.
- Changes begin on a beat or on a word, never in between.
- Only music with a clear licence. Over 60 s, one copyright claim blocks a Short everywhere. Our own engine music, YouTube Audio Library (some tracks need credit, look at the licence column) or CC0. No song from inside a Roblox game.

## 7. Effects
**Effects list** from the shot list: time, what we see, which sound, how loud, near or far. Each belongs to something visible or to something we shall see soon.

- **Impact in three layers:** click (contact, exactly on the frame), body (weight), rest (debris, room). Only the click has to be exact.
- **Whoosh:** loudest point *on* the cut or the contact, not after it. Only for something really fast.
- **Place:** each set has its own air (wind, engine, birds, crowd). Changing it on the cut makes the cut disappear.
- **Leitsound:** the impossible thing has one sound nobody else has.
- Two or three effects that are funny because they are too small or too serious.
- Every visible contact in the front of the picture needs a sound. In reference 1 only seven sounds could be tied to a picture; the others are missing or buried under the voice, and the pictures lose weight.
- Vary repeated sounds by pitch and level. The same step twice sounds like a machine.
- Empty 0.3 to 0.8 s before the biggest hit. Loud is only loud after quiet.

## 8. Mix
- Voice always wins: 10 to 15 dB over everything else on average, no line under 6 dB (references on average: 14, 12, 8).
- Music under speech 15 to 20 dB below the voice, going down in 20 ms and up in 300 ms. It may rise in gaps longer than 0.4 s.
- Effects 3 to 6 dB under the voice peaks. Only the biggest hit may be higher.
- Final: -14 LUFS (±1), true peak at most -1 dB. Check in mono and on a phone speaker: low rumbles vanish there, so give them something above 150 Hz.
- Loudness is a story tool: at least 6 dB between the quietest and the loudest scene.

## 9. Sync
**What must be fixed and what may stay: `video-master`, `sync.md`.** Our engine takes voice, mouths, cuts, captions and effects from the same word times, so exact is the normal case and needs no polishing by hand.
Plan it like this: cut 100 to 170 ms before a line starts · reaction 0.1 to 0.3 s after its cause · sound of a visible hit on the frame or one after · music turns on a word.
Test the exported file: `sync_check.py` (levels P0 to P3), and `render.mjs --mouths` before the long render. An error that grows from start to end means a wrong frame or sample rate: fix the source.

## 10. What we cannot do
Nobody here can hear. We measure pitch, level, timing and words. "Sounds natural" needs his ear: send him a voice-only file at gate 2, before pictures cost time. Bluetooth headphones delay sound, so check sync on the phone speaker.
