# engine: Three.js scene engine (render = pure function of t)
```
node render.mjs --ep ../episodes/shorter --stills 1.2,3.4 --scale 0.5 --out stills_tmp      # quick looks (540x960)
node render.mjs --ep ../episodes/shorter --shot S05 --scale 0.5 --out stills_tmp            # start / middle / end of one shot (comma list ok)
node render.mjs --ep ../episodes/shorter --probe 1.2,3.4 --out stills_tmp                   # composition probe -> probe.json (no pictures)
node render.mjs --ep ../episodes/shorter --from 0 --to 73.2 --workers 2 --out ../out/shorter.mp4 --audio ../episodes/shorter/mix.wav
```
`--shots file.json`, `--timings file.json` use other files. Browser API: `await window.EP.load(epUrl,opts)`, `EP.renderAt(t)`, `EP.probe(t)`, `EP.shotAt(t)`.
timings.json is used if it exists, otherwise timings.draft.json. lipsync.json is used if it exists, otherwise mouths are driven from word timings.

## Scale and ground
1 unit = 1 stud. Actor `scale` 1 = natural size: max, dot, other kids 5.0 studs; adults (dad, mom, mayor 6.4, pizza, grandma, town*) 5.8. So max 0.72 = 3.6 studs, dot 0.6 = 3.0.
Actor/prop `pos[1]` is the height ABOVE the local ground (engine knows road is 0.3 lower than the plaza; 0 = feet on the ground everywhere).
Eye height = about 0.88 x height. +x is screen right when the camera looks toward -z.

## shots.json additions (all optional)
- any track value can be a constant or `[[ANCHOR,value],...]` (scale snaps with overshoot + squash; prop pos/yaw/rot/scale/visible interpolate; add 3rd item ease: `linear|in|out|inout|snap|bounce`)
- shot: `captionY` (0-1, default .66), `noCaption`, `extras`: `"none"|"few"|"all"|"crowd"` (default few; crowd = ring of onlookers around the statue leaving a gap at Max), `state` (below), `dof` 0-1 (soft background, default by size), `expMul`, `flash`, `mono` 0-1
- actor: `stilts`: studs of lift (constant or track, e.g. `[["L17",2.4],["L17+0.4",0]]`), `hold`: {"R":propType,"L":propType} , `faceMess`: "cake", `hidden`: true, `ride`: propId (sits on the prop)
- act: `yaw` (turn to), `lean`, `amp` (pose size 0.5-1.5), `mouth` 0-1 force, `to`+`dur` works with any pose (walk/run animate steps, others slide)
- prop: `attach`: {"actor":id,"to":"handR|handL|head|back|feet","off":[x,y,z]}, `rot`:[x,y,z] deg, `visible` true/false/track, `params`

## Sets (built to direct/REQUESTS.md R1; numbers there are valid)
**square**: paving x -13.5..13.5, z -12..8; curb z 8.2; gutter z 8.4..9.85 and road z 9.85..20.2 are 0.24 LOWER (pos y stays 0 = on that ground); far sidewalk z 20.6..25, houses facing back at z 27.
Door house: front wall z -8, door centre x -9, doormat (-9,0,-6.8). Statue (8,0,-3) yaw -18. Hydrant (6.4,0,7.4). Drain grate (-4.5,0,9.1), gap at local +0.32 (x about -4.2). Lamps (-12.6,2) (12.4,-1) (-1.2,-11); benches (11.6,3.2) (-12.4,-2.4); planters (-12.4,-6.2) (-5.8,-7.2) (12.6,-6.2) (12.4,6.6); trees (-18,-5.5) (14.6,-7.8) (17.5,3.2) (-2.2,-13.2); mail box (-13,6.2). Clock tower (-2,-32). Free acting area x -5..6, z -7..8.
Statue and hydrant are drawn automatically if a shot does not list them; broken hydrant + jet + gutter water + headless statue carry over to later square shots (not into a `day` flashback after dusk began, water stops in `golden`).
The set's own grate is drawn unless the shot has a `grate` prop or `drainOpen:true`.
Background people walk/chat by themselves; they vanish if closer than 6 to the lens or 2.2 to an actor. `extras:"none"` turns them off.
**kitchen**: room x -7..7, z -5.2..13, ceiling 10; front is open. Table x -3.6..1.0, z -1.6..0.8, top 2.5; back window x -2.3..1.0, y 4..7.7 (behind the person at (-0.8,0,-2.6)); counter x -3..2.2 (front z -3.5); fridge (-4.4,-4.15); height chart x 3.0, y 0.1..6.7 on the wall z -5.1; clock (3,8.35); rug centre (0,0,6) 6x4; sun comes through the LEFT wall window (z -2.8..3.6). Door in the right wall z 1.2; chairs (-4.5,-.4) (2.35,.5).
**drain**: x -5.5..5.5 (ledges to 4.65), z -7..16, water surface y 0.9 (floor 0), pipe mouth centre (0,2.4,-7) r 2.6, ceiling 13 with grate opening x -3..3, z -3.8..-0.2, light shaft falls on (0,1,-2.5).
NEW props (script change): soupbowl(`pencil`: true = half pencil sticks out, default true; it bubbles and steams; 1.07 radius, 0.86 high) spoon ladle (both can be `hold`) chefhat. Easiest: actor `wear:{"chefhat":true}` (oversized, wobbles on reactions).
Stilts: `stilts:2.2` ALONE lifts the actor (feet at 2.2, trousers and poles reach the ground). Leave pos y at 0. (If pos y already is about the same height the engine does not add it again.)
Props: pencil(2.25 long along x; `crack` 0-1, `half`) halfpencil pizzabox phone goldhead statue(`head`,`backwards`) hydrant(`broken`: bool or ANCHOR) waterjet gutterwater(`from`,`to`) grate football stilts(`inBin`) books(`h`) broccoli plate cakeplate vacuum tinyhat magnifier fork hat toycar stool trashbin splash sign(`text`).
Faces also: chew, blank. fx: shrink_puff sparkle dust tears sweat confetti flash speedlines (`scale` optional).
Probe: `probe(t)` -> {shot, actors:[{id, head:[x0,y0,x1,y1], body:[..], facing(1 = face to lens), onScreen, blocked:null|"set"|"prop:.."|"actor:.."}], inside:null|text, captionY}. Captions move away from heads by themselves (per shot) unless `captionY` is set.

## Added 27 Dec 2026 (review round 1)
- actor `palm: {actor, hand:"L"|"R", off:[x,y,z], until: ANCHOR}`: this actor stands on the other actor's hand. Use it for every tiny person who is carried; never place them by numbers.
- pose `pull_down`: on one knee, both arms straight to the ground (pulling something up). Vary `lean` for each pull.
- prop `heightmark` (`params.text`): a red mark with a name on the height chart.
- Blinks never happen on a cut, on a face change or while that person speaks.

## Added in 3.0.0
- `render.mjs --continuity out.json [--fps2 8] [--only S01,S02]`: positions, contacts and jumps, no pictures. Normal use: `node direct/continuity.mjs EPISODE` (judges them).
- shot: `allow: [{who, what, why}]` = wanted contact (`what: "turned"` = this speaker shows his back on purpose; no `*`, always a reason); `later: true` = time has passed, people may be gone. Line in `script.json`: `offscreen: true` = speaker is meant to be unseen; `hold: true` = wanted pause.
- Chunks in `OUT.parts/` are named after a hash of engine code, options and the shots, words, captions and mouths inside them: running the same command again draws only what changed.
