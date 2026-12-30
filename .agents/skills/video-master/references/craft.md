# Pace, voice, sound, camera, cutting, captions

Numbers live in `config/approved.json` when a repo is present; the ones here are the same.

## Pace: 1.42 x normal, as the viewer feels it
**For story Shorts, Roblox included.** Other kinds start from the table in `knowledge/retention.md` section 5, at the quick end of its span because the owner likes it lively; he hears 30 seconds before the rest is made. The order below holds for every kind.

Normal talking over a whole video, pauses included, is about 2.5 words a second. Default is **about 3.55 (fine: 3.25 to 4.1)**: the owner wants it lively, never slow (hits: 3.3 to 4.6).

Get there in this order. Speeding up the file is the **last** step:
1. **Words:** cut filler, repeated information, everything the picture shows.
2. **Sentences:** short, one thought, strong word at the end.
3. **Delivery:** ask the voice for "quick, lively, talking to a friend"; take it again if it drags.
4. **Pauses:** inside a line at most 0.35 s, between lines at most 0.45 s; the next line may start under the old picture.
5. **Tempo:** at most x1.25, pitch unchanged. Listen, or let the speech model read it back: every word must still be clear.

**Keep** the pauses that work: before the punchline, at the shock, before the last line. Two to five per video, marked as wanted.
Pace that is only counted while somebody talks hides the pauses. Both first videos talked at 3.3 but felt slow: 1.0 x normal with everything included.
Number right, but does it sound hurried, unclear or flat? Then it is wrong. Compare with a reference video and let the owner listen: no number proves that a voice sounds good.

## Voices
- **Ask before every video** whether he gives the audio or you make it. His audio: fit pictures to it, do not re-voice it. Every person has an own voice: different in at least two of pitch, speed, roughness, rhythm. Never one voice for all unless he wants it for that video.
- Every line gets a verb and a listener ("begs her sister"), a feeling, a strength. Neighbours differ.
- Never the voice of a real person without a written yes. Licence must allow paid videos.
- A wrong or missing word is a new take. One measurement alone is no reason for one.

## Sound
- Words first: at least 6 dB over everything else, never under 3. -14 LUFS, peaks at -1 dBTP or lower.
- An effect belongs to something visible or to the place. If nobody misses it, leave it out.
- Quiet room sound under each place, so cuts do not fall into a hole. Music follows the scene, gives way to words, stops once for the biggest moment.

## Camera and picture
- Still by default. Moves: follow, reveal, realise, loneliness or scale, impact, one comic snap. Clear moves in 10 to 30 % of shots; no zoom at a standing face out of habit.
- The thing the line is about is the clearest thing in the frame: not hidden, not cropped, not under a caption. Hands and eyes do what the line says.
- Wide for place and scale, close for feelings and objects. Low for power, high for small.
- One mood of light per place. Faces keep their colour. Median brightness about .25 to .50.
- One strong pose beats three small ones. Do not animate for the sake of movement.

## Shot plan (before building)
`id · start and end word · size, camera position · who is where · what they do · props · camera move and why · feeling · how it leaves`

## Cutting
Cut for information, reaction, action, a new speaker. Hits average 1.7 to 1.9 s a shot; that is a comparison, **not a target**: a funny or sad face may stay. Stay 0.5 to 1 s after a punchline. Big moments at least about 1 s.

## Captions
1 to 3 words, white with a dark edge, key word coloured, about two thirds down. Never on a face, a sign or the thing the line is about. Bottom 20 % stays free.
