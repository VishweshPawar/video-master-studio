# Why Nine Mountains looked and sounded good, and what must not be lost

His verdict (27 Dec 2026): "I can see substantial improvement in the video quality, but the story and storytelling and the hook is literally shit."
So this file protects the **pictures and sound**. It does not certify the story. For the story see `story.md` and lesson L01 (`learn.py find L01`).

Not tested: which of these made the biggest difference. No side-by-side of single changes was made. Keep them all.

## Picture (our own renderer, `studio/engine`)
three.js inside headless Chromium, software drawing, no GPU, no game assets. Every picture is a pure function of time, so any second can be re-rendered exactly.
| Layer | What it does | Where |
|---|---|---|
| Bevelled blocks | edges catch light, so blocky does not look flat | `geo.js` |
| Painted textures (fabric, wood, stone...) | surfaces are not single colours | `textures.js` |
| Own lighting | sun, sky, ground bounce, fill, rim light, lamps | `mat.js`, `light.js` |
| Two shadow maps | a sharp one around what the shot looks at, a wide one for the set | `main.js` |
| One light preset per mood | `snowgold`, `snowlast`, `storm`, `lee`, `snownight`...: a mood change is a story beat | `nine.js` |
| Ambient occlusion | contact shade in corners. **Sample depth at pixel centres**, or shaded faces get stripes | `post.js` |
| Depth of field by shot size | close = soft background (ECU .95 to EWS .2) | `main.js` |
| Bloom, ACES tone curve, colour grade, vignette, grain, fog | a film picture, not an app screen | `post.js` |
| Life | faces with gaze and blinks, mouths from the real voice, walking feet that land on words, cape and braid, snow and dust | `face.js`, `main.js`, `nine.js` |

Exposure: snow needs less than a town, with blue shadows. No burnt-out faces.

## Direction
- 65 shots in 102 s, median 1.44 s, only 6 with a moving camera. Every shot has a reason in words.
- Scale told by pictures: a mountain through a gate; a woman no taller than its toe.
- One frame held while one thing changes (sun there, sun gone; flag drops and flakes fall straight).
- Big moments get a minimum length in seconds (about 1 s or more); the build warns when the voice makes them shorter.
- No blink on an important look or right before a cut.
- A missing thing is shown as a frame that is filled later.
- Weather is shown by things it hits.

## Sound
- One real acted recording (ElevenLabs, expression tags kept), only a low cut, a little speed and level.
- Effects and score are our own code. The tune has nine notes for nine bells; the tenth is heard only when somebody counts ten. **Give each story one sound idea that carries the plot.**
- Music gets quieter under the line that matters. -14 LUFS.
- Word times by letter-by-letter alignment; mouths, cuts, effects, captions all hang on them.

## Process (most likely the real difference)
1. Look at stills after every change, never trust a number alone.
2. A fresh reviewer at each gate who tells the story back from pictures only.
3. Full-size frames before delivery (stripes and a second mouth were invisible on small sheets).
4. To find the cause of a picture fault, switch effects off one at a time and compare. A guess about shadows was wrong this way; it was the occlusion.
5. A check that was changed must still fail on a planted fault.

## What changed from the video before (Every Lie Makes You Shorter)
His feedback then: strong pictures, slow, robotic voice, moderate sync, weak story. Then: voices generated on this computer. Now: an outside recording, new word alignment, extended sync check, a written story with plants checked by a tool, walking mountains, a snow world with seven light moods, cape, braid, storm, and picture-only review. The base renderer is the same one.
