# Directing grammar (Short Studio)
Decide per BEAT, in this order: 1. what must the viewer look at? 2. what size shows it? 3. from where (height, side)? 4. does anything force a move? (usually no) 5. on which word/action does it end?
Maths and solver: `cam.mjs`. Checker: `node direct/lint_shots.mjs shorter`.

## 1. Numbers (9:16, vertical fov, kid = 5 studs, head = 1.2 studs)
Distance for a shorter kid = distance x scale. Frame width = 0.5625 x frame height H.
| Size | H (studs) | Width | Head share | fov 35 | fov 40 | fov 45 | fov 50 | Eyes at y | Use |
|---|---|---|---|---|---|---|---|---|---|
| ECU | 1.9 | 1.1 | 63 % | 3.0 | 2.6 | - | - | .42 | once, the decision. No caption overlap possible: keep it under 1 s or silent |
| CU | 2.9 | 1.6 | 41 % | 4.6 | 4.0 | 3.5 | - | .36 | the feeling, the punchline face |
| MCU | 4.6 | 2.6 | 26 % | 7.3 | 6.3 | 5.6 | 4.9 | .34 | a spoken line. Workhorse |
| MS | 7 | 3.9 | 17 % | 11.1 | 9.6 | 8.4 | 7.5 | .36 | line + gesture, one person and the place. Workhorse |
| MLS | 10.5 | 5.9 | 11 % | 16.7 | 14.4 | 12.7 | 11.3 | .38 | body action, two people in profile |
| WS | 18 | 10 | 7 % | 28 | 25 | 22 | 19 | .45 | geography, size gags, crowd |
| EWS | 45+ | 25 | <3 % | - | - | 54 | 48 | .5 | loneliness, once |
| OTS | far face as MCU/MS | | 14-28 % | | | | | .36 | near shoulder/head covers 20-35 % of the width, at the edge |
| INSERT | fills 50-80 % of the width | | - | | | | | | thing that must be read: 0.6 s + 0.25 s per word |
Lens: faces fov 30-40; MS/two-shots 38-45; wides 45-55. Above 45 never on a face (except the comic snap).
Horizon: on or slightly above the shoulders of a standing subject, never through the neck/eyes. Captions live at y .60-.70: chin above .58, no hands or signs that matter there.
Keep important things in x .11-.83, y .12-.68. Look room: looking screen-right sits at x .38-.44; looking left .56-.62.

## 2. Beat -> shot
| Beat | Size | Camera height / angle | Side | Camera | Length |
|---|---|---|---|---|---|
| Hook: the impossible thing | MLS-MS with a full-size person beside the tiny one | knee height of the big person, so the small one is centre and the big one towers | 3/4 front | locked | 1.5-2.5 s |
| Rule told by the narrator | show it HAPPEN on a person, MS | eye level | 3/4 | locked | 1-2 s |
| Joke 1-2-3 | set-up MS, payoff size change (MLS or insert) | same axis is fine if size ratio >= 1.6 | same side | locked, pop on the word | 1-1.6 s each |
| New place | WS <= 1.5 s, or open on a detail and reveal | 1.2-2 x head height, pitch -5..-15 | sets the line | locked, or one crane | 1-1.8 s |
| Hero introduced | MS -> MCU | hero's eye level | 3/4 front | locked | 1.5-2.5 s |
| Planted detail | INSERT, or MS with the detail lit in the clean third | object level | on axis | locked | >= 1.5 s, and again inside a wider shot |
| Lie | MCU of the liar (face must be free) | liar's eye level | camera side A | locked | the line |
| Shrink | MLS side-on with a fixed ruler in frame (door frame, table, adult) | table height | profile/3/4 | LOCKED, or the size change cannot be read | 0.8-1.2 s |
| Being small | adult/thing OTS looking down, then floor-level look up | high = what they see; low = what he feels | reverse | locked | 1.2-2 s |
| Reaction | MCU/CU of the OTHER person | their eye level | reverse, same side of line | locked | 0.8-1.5 s, starts 0.2 s after the cause |
| Realisation / decision | MCU -> CU | hero's eye level | front 15-25 deg | the ONE push-in, 1.5-3 s | 2-4 s |
| Crisis / countdown | alternate MS action and INSERT clock, getting shorter | low, close to the floor | screen direction constant | follow, small shake on impact | 1.6 -> 0.7 s |
| Confession / truth | CU, then hold | eye level (equals) | nearly frontal | locked | 2.5-4 s, the longest shot |
| Grow back | same framing as the biggest shrink, reversed | low | same side as the shrink | locked or a slight tilt up | 1-1.6 s |
| Payoff wide | WS, two people small in a lived-in place | above heads | pull motivated by who is there | the ONE pull-out | 2-3 s |
| Loop | match the first frame: same camera, same screen positions | | | locked | 0.8-1.5 s |

## 3. Shortness is the visual idea
- Angle carries status: camera BELOW his eyes when he feels big (while bragging), AT his eyes when we side with him, ABOVE when the lie has cost him. Move one step down that ladder with each lie; undo it with the truth.
- Never re-frame him to the same picture size after a shrink. Keep one world framing and let him slide down in it; the next shot goes to HIS eye level where doors, chairs and shoes become giant.
- Always one thing of known size in frame (door handle, table edge, adult's knee, cup).
- Below scale .5: camera at .3-1.2 studs from the floor, fov 40-50, foreground object bigger than him.

## 4. Camera: locked is the default
`move: null` = locked (the engine may add handheld below 0.3 % of the frame). A move is allowed only with a `why` naming one of:
1. **follow** a body that travels; 2. **reveal** something out of frame that answers the line; 3. **realisation push**; 4. **pull-out** for scale or loneliness; 5. **impact** shake; 6. one comic **snap** (fov or whip) in the whole video.
Limits: at most 30 % of shots move; at most 2 pushes; 1 pull-out; 1 snap. Push = truck the camera, never fov, 12-18 % framing change (H 4.6 -> 3.9), 1.2-3 s, ease in/out, starts after the thought begins, arrives 0.2-0.4 s BEFORE the cut and rests (or cuts on a movement). Push toward the eyes along the lens axis, so the face stays on its spot; never drift past a face or toward an empty side.
Never: move on a line of information, move in two consecutive shots unless it is one follow, reverse a move within 1 s, move while a sign must be read, pan at 4-60 deg/s (it strobes).

## 5. When, where and why to cut
A cut needs ONE of: new information, reaction, new speaker, new place/time, object to read, change of power. No reason = stay.
- **When**: on the word that names the thing (0-2 frames early); on the fastest part of a motion (turn, stand, door, shrink); on the look (he looks -> cut to what he sees). Not in the pause after it, not at a full stop by habit.
- **Not yet**: after a punchline or an emotional line hold 0.5-1 s on the face. Reaction shots breathe: listener first absorbs (0.3 s), then changes face, then cut.
- **J cut**: next voice starts 0.2-0.4 s under the current picture when the listener's face is the news. **L cut**: go to the listener on the word that hurts, let the speaker finish off screen. 3-6 of these in a minute kills the "one sentence = one picture" feel.
- **30 degrees**: same subject twice in a row = 30 deg or more of direction change, or size ratio >= 1.6 on the same axis.
- **180 degrees**: first shot of a scene sets the line (between the two who talk). All cameras stay on that side. Cross only on a neutral shot (insert, frontal single, new entrance) or in a move.
- **Eyelines**: A looks right -> B looks left. Eyes go UP to a bigger person and DOWN to a smaller one; singles copy that height (adult seen from the kid's height, kid seen from the adult's).
- **Eye trace**: the new focus point sits within ~20 % of the frame of the old one, unless the jump is the joke.
- **Vertical two-shots**: stack in depth, never side by side facing the lens. Near shoulder low at the edge, far face above it. Floor-level kid + adult face above = the natural 9:16 two-shot of this story.
- **First line of a new speaker**: his face is visible and free.

## 6. Rhythm (60-70 s, average 1.6-2.0 s per shot)
Hook 2.0 | rule 1.5 | jokes 1.0-1.3 | hero + plant 2.0-2.5 (first breath) | lies 1.6 -> 1.2, tighter each time | crisis 0.7-1.2 | silence / decision 2.5-4 (the longest) | turn 1.2 | payoff 2-3 | loop 1.
The change of pace matters more than the average. Two long shots per video, both on faces.

## 7. Staging
Every shot: one subject doing one readable thing, one other person who wants something else, one background thing alive (but quiet on the punchline).
Stagger reactions 0.1-0.3 s, never all at once. Bodies 30-45 deg open to the lens; heads turn before bodies. Hands away from the torso so the pose reads as a silhouette. Extras never stand in front of a face or stare into the lens. Something in the near foreground in at least a third of the shots (table edge, shoulder, fence).

## 8. Loop
Last frame = first frame: same set, camera, light, screen positions. The last line runs into the first line. Cut the last shot before its motion settles, so the restart feels like a cut on action.

## 9. Check against the lead's measurements (36M and 10M hits)
Average shot 1.68 / 1.87 s, median 1.6-1.8, longest 4.4-4.8, 8-12 cuts in the first 15 s. Only 9-18 % of shots push in by more than 6 %, 5-11 % pull out.
So "at most 30 % of shots move" is the ceiling; the plan is 10-15 %. Everything else is locked or drifts under 6 %: people move, the lens does not.
Move the ACTOR toward the lens (car drives up, girl steps in front) when a shot needs to grow: same effect as a push, always motivated.

## 10. Working method (what made the difference here)
1. Author shots as "this eye point, this frame height, from that side" (`build_shots.mjs`) and let `cam.mjs` solve the camera: no hand-typed positions, no accidental angles.
2. `node direct/build_shots.mjs && node direct/lint_shots.mjs --table` then `--probe` (asks the engine which speaking/acting face is cropped, blocked, turned away or under a caption), then `direct/look.sh tag [ids]` and LOOK. Numbers miss what a contact sheet shows in a second.
3. **Cheat the look.** Two people who really look at each other show the lens two ears. Let each look at a point between the partner and the lens (30-40 deg off the lens axis); the eye reads it as contact.
4. **Cheat the position.** Between cuts move people up to 1.5 studs so both faces are free; nobody notices.
5. Raised arms (`shrug`, `both_up`) hide the neighbour's face and `hold_forward` hides the mouth: check arms before cameras.
6. Extras behind the hero: either their head is in frame or they are far enough back that it is. Never a row of headless chests.
7. Ground-level + close (camera y .7-1.3, H 2.5-5) makes a tiny person feel tiny; a high wide shot only makes her small on screen.
8. One locked frame reused for a repeated gag (three lies, first/last frame) is worth more than three new angles.
9. New voice timing: rebuild, then read the average. Above 1.9 s: put a name back (`DROP=''` = all optional shots). Below 1.35 s: drop `run` too.
