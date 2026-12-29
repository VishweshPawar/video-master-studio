# Roblox Short Studio: shared contract (read fully before working)
Goal: 9:16 (1080x1920, 30 fps) "In this town..." story Shorts good enough to sit beside the current hits. Episode slug: `shorter`
(premise the user picked: in this town every lie makes you shorter). About 60-70 s. Everything ORIGINAL: no Roblox logo/assets/official faces, no other
creator's characters/scripts/audio. Free tools, licence OK for monetised YouTube. Must later also run on a Windows laptop with no GPU, 7.7 GB RAM.

## Why the last three videos were rejected (never repeat)
1. ONE narrator voice (Kokoro am_puck 1.18x) read everything, no characters speaking, no emotion, no real pauses.
2. Camera was interpolated start->end (slow zoom) on nearly every shot, often drifting at faces for no reason, awkward angles.
3. Story was a list of examples plus a moral: no hero goal, no plant/payoff, no crisis, 30 s.
4. Cuts followed sentences, not actions/reactions. 5. Bland flat light, empty sets, few reactions, weak sound.

## Measured from real hits (6M-36M views; frames in (research notes, not included) - LOOK at them; scripts in (research notes, not included))
- Length 45-148 s. CORRECTED pace: 197-276 words/min over the whole video, median about 250 (about 4 words/s incl. pauses). "In This Town, You Get 1,000,000 Steps" (36M): 61 cuts in the first 101 s = a cut every ~1.65 s, range 0.4-4.8 s.
- Shape: rule + stakes (0-8 s) -> 3 fast funny consequences -> hero whose trait is the problem -> a planted detail -> crisis with countdown/tension ->
  hero uses the RULE'S OWN LOOPHOLE -> town changed -> last line flips the rule or pays off a small early joke.
- Pictures: hero big in the lower-middle, medium/close shots with real backgrounds, over-shoulder shots, object inserts (hand, sign, counter), low angle for power,
  high angle for small. Film light: golden hour, blue night with one warm lamp, dark interiors, atmosphere haze. Dense sets, trees/houses/fence/road. Blocky R6 bodies.
- One- or two-word captions, centre-lower third (y about 62-68% of frame), small-medium, white, key word yellow.

## Folders and owners (write only in your own folder)
- `episodes/shorter/script.json`  SCRIPT worker   - `episodes/shorter/shots.json` + `direct/` DIRECTOR worker
- `engine/` GRAPHICS worker       - `sound/` SOUND worker (+ `episodes/shorter/{mix.wav,lipsync.json,cues.json}`)
- voice: voice/act.py (voice worker, separate) -> `episodes/shorter/voice/{line_id}.wav, voice.wav, timings.json`
- The lead integrates, renders the full video and owns the final file.

## Data formats
script.json: {"title","rule","hook","logline","loop_note","characters":[{"id","name","age","look","voice","trait"}],"places":[{"id","desc","light"}],
 "lines":[{"id":"L01","speaker":"narrator|<charId>","text","emotion":"neutral|excited|nervous|angry|sad|shocked|whisper|warm|laughing|deadpan|relieved|scared",
 "intensity":0-1,"pause_before":s,"pause_after":s,"see":"what the viewer sees, concretely","beat":"hook|rule|joke|hero|plant|crisis|turn|payoff|loop","sfx":["..."]}]}
timings.json: {"dur":s,"lines":[{"id","speaker","text","start","end"}],"words":[{"w","start","end","line"}]}  VOICE IS THE CLOCK. Until it exists use episodes/shorter/timings.draft.json (same format, SCRIPT worker estimates it).
shots.json: {"shots":[{"id":"S01","at":ANCHOR,"set":placeId,"light":"day|golden|night|dusk","size":"ECU|CU|MCU|MS|MLS|WS|EWS|INSERT|OTS","why":"reason for the cut",
 "cam":{"pos":[x,y,z],"look":[x,y,z],"fov":deg,"move":null | {"type":"push|pull|pan|truck|tilt|follow|crane|whip|shake","to":{"pos","look","fov"},"from_t":ANCHOR,"dur":s,"ease":"inout|out|snap","why":"..."}},
 "actors":[{"id":charId,"pos":[x,y,z],"yaw":deg,"scale":1 | [[ANCHOR,1],[ANCHOR,0.8]],"acts":[{"at":ANCHOR,"pose":name,"face":name,"look":actorId|[x,y,z]|"cam","blend":s,"to":[x,y,z] (optional walk/run target),"dur":s}]}],
 "props":[{"id","type","pos","yaw","scale","params"}],"fx":[{"at":ANCHOR,"type":"shrink_puff|sparkle|dust|speedlines|flash|tears|sweat|confetti","pos"}],"sfx":[{"at":ANCHOR,"cue":name,"gain":0-1}],"transition":"cut"}],
 "captions":{"keywords":[...]}}
ANCHOR = seconds number, or string "L03" (line start), "L03.e" (line end), "L03.w2" (start of 3rd word, 0-based), each with optional "+0.15"/"-0.1". Shot ends where the next begins.
World: 1 unit = 1 stud, y up, ground y=0, a kid is 5 tall, adult 5.8, characters face +z at yaw 0 (yaw degrees, + turns toward +x). Rendering is a pure function of time: no Math.random at render, no state between frames.
lipsync.json: {charId:[[t, openness 0-1], ...]} at 30 fps steps; also captions use timings words.

## Names everyone must support (graphics implements, director may use only these; add via NOTES.md)
poses: stand idle_talk walk run point shrug hips arms_crossed both_up hands_on_head hands_on_face cower reach_down look_up look_down wave hold_forward jump fall sit kneel hug sneak lean_in facepalm
faces: neutral happy grin smug worried nervous scared shocked angry yell sad crying suspicious deadpan sleepy laugh relieved whisper
cues: whoosh pop shrink_slide grow_rise boing thud ding gasp_crowd crowd_murmur heartbeat clock_tick door_creak door_slam footsteps_run crickets birds wind splat record_scratch riser hit sparkle cheer

## Machine rules
2 CPU cores and 7 GB RAM are SHARED by several workers. Use `nice -n 10`; test with a few stills at half size (540x960); never render the full video (the lead does). No long sleeps.
Playwright + Chromium + ffmpeg + python are installed. Stop only processes you started. Do not spawn further agents. Do not download YouTube videos.

## Added by the lead: per-shot measurements (0.1 s sampling, whole videos)
| hit | shots | average shot | median | longest | shots that push in >6% | shots that pull out >6% | cuts in first 15 s |
|---|---|---|---|---|---|---|---|
| 1,000,000 Steps (36M) | 66 | 1.68 s | 1.6 | 4.8 | 9% | 5% | 8 |
| GIANT Only Moves in the DARK (10M) | 74 | 1.87 s | 1.8 | 4.4 | 18% | 11% | 12 |
| My Neighbor Had My Dog Arrested (17M) | 86 | 1.68 s | 1.4 | 8.8 | 29% | 5% | 13 |
Voice of the dog story: pitch spread 5.2 semitones SD.
So: most shots do NOT zoom. Life comes from characters moving, drift under 6%, and cutting. Voice of GIANT: pitch spread about 4.7 semitones SD, median 154 Hz.
