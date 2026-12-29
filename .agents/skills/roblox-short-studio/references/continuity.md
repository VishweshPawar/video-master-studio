# Physical continuity: nothing passes through anything

Viewers forgive simple movement. They do not forgive a body inside a wall. Plan it away, let the program look, then look yourself.

## Plan it away
- **Room:** a person is 2 studs wide, 3.7 with arms, 1 deep. Two people talking stand at least 2.6 apart; at least 1.5 from walls and furniture. Coordinates of all furniture: `studio/engine/README.md`.
- **Path:** walking crosses no furniture and no person. Check start, middle and end.
- **Hands:** things are attached, never placed beside a hand: `hold`, `attach` (hand, head, back), `palm` for somebody carried. A handover is one prop with a `path` of its own, in front of both bodies.
- **Feet:** `pos` y = 0 is the ground everywhere. Heights only for jumps, stairs, chairs.
- **Joining scenes:** who stood where, with what in which hand, wet, dirty, day or night? The next shot of the same scene starts there. A jump in place needs a cut to somewhere else or a new size.
- **Cannot be solved?** Change the shot: other side, closer, shorter. That is a full solution.

## The check
```
node studio/direct/continuity.mjs EPISODE               # P0 and P1 findings, exit 1 if there are any
node studio/direct/continuity.mjs EPISODE --all         # P2 and P3 too, for information
```
About 5 s for a video. It looks 8 times a second at oriented boxes around head, body, arms, legs, set pieces and props:
| Finds | Level depends on |
|---|---|
| body, limb or head through set, prop or another person | depth, share of the picture, seconds, and **whether the lens can see the seam** |
| floating or sunk feet | height, visible or not |
| a leap within one frame | distance, visible or not |
| somebody gone or suddenly there | P2: after a cut it may be wanted |
| a speaker who is never seen in his own scene | P1 |

**Wanted contact** (hug, lying in bed, hand in a box) is written into the shot, not tolerated silently:
`"allow": [{"who": "dot", "what": "max", "why": "she hugs him"}]`. `what`: person, prop, `set`, `air`, `ground`, `gone`, `unseen`, `jump`. Every entry has a reason a stranger understands. `"later": true` on a shot says: time has passed. `"offscreen": true` on a line: the speaker is meant to be unseen.

## Then look
The program knows boxes, not meaning. Look at start, middle and end of every shot and at each touch in full size: scale and perspective, hands really on the thing, shadows under the feet, hair and capes. It does not see: cloth, hair, thin parts, wrong meaning.
Level with `priorities.md`. A crossing nobody can see is not a fault.

Known open findings of old videos are in `tests/baseline/continuity_*.json`; they do not fail the tests, new ones do.
