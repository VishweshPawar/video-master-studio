# Handoff to the Roblox maker (`roblox-short-studio`)

**Open it twice:** at the brief (its limits apply before the first idea) and again for the handoff.

Order for a Roblox Short: `learn.py start` and the last productions -> this skill to the approved script -> `story.json` -> `roblox-short-studio` from its step 3. Its own files are right if this page has gone stale.

**Its limits:**
- **Three pitches first**, at most four lines each (first line · who can lose what, visible in the first 3 seconds · what goes wrong within 10 seconds · ending), really different, with one recommendation. The owner picks **before** a script is written.
- Their concept test (9 of 12) instead of our idea score; their hook test (8 of 10) on top of ours.
- 45 to 90 seconds · 3.0 to 3.4 words a second (3.5 at most) as **overall** pace, silences included; inside that band their guide also wants fast and slow parts · first line 14 words or fewer · average sentence 4 to 9 words, none over 18 · "In this town" in at most one video of four · two or three people who matter · own voice for each character · hook family, shape, tone and ending different from the last videos.
- Word budgets: 45 s 135-155 · 65 s 195-220 · 90 s 270-305.
- **Decide this before the idea:** a quiet, slow story does not fit their pace band. In our test a tender script with 108 words in 60 s failed their check on exactly that point, while a script planned with these limits passed with 0 FAIL. So choose an idea that carries the words, or ask the owner for an exception first.
- Before every video he is asked: his audio or yours. Fast mode in the cloud; on his own computer he is asked for the mode too (`AGENTS.md`).

## From our script to `story.json`
Start from `../roblox-short-studio/examples/story.json`. Their `../roblox-short-studio/references/story.md` section 8 explains the fields.

| Our part | Their field |
|---|---|
| title, one-sentence premise, target length, tone | `title`, `premise`, `target_s`, `tone` |
| rule of the world (16 words or fewer), world | `rule`, `world`, `world_type`, `why_only_here` |
| person, want, flaw, fear, who can be lost | `hero` {`name`, `want`, `flaw`, `fear`, `can_lose`}, `hero_type` |
| turn and what it changes | `twist`, `new_meaning`, `twist_type` |
| hook family, structure, ending | `hook_type`, `shape`, `ending_type`, in **their** words |
| visible number or object | `status_device` |
| list of open questions | `questions` [{`q`, `opens`, `closes`}] with line ids, 3 or more |
| plants and payoffs | `plants` [{`what`, `line`, `payoff`}], 2 or more, a fifth of the video apart |
| people and voices | `cast` {name: {`name`, `age`, `look`, `voice`, `trait`}} |
| places | `places` [{`id`, `desc`, `light`}] |
| each spoken line | `lines` [{`id`, `speaker`, `beat`, `emotion`, `text`, `see`}] plus `new`, `do`, `stress`, `pause`, `action_s`, `gap_after`, `sfx`, `hold` where needed |

| Our tag | Becomes |
|---|---|
| `[SEE: ...]` | `see` on the line it belongs to |
| `[SFX: ...]`, also humming, laughing, breathing without words | `sfx` on that line. It is not a spoken line |
| `[PAUSE: x]` | `pause: x` on the line **after** the silence, plus `"hold": true`, or their pace tool shortens it |
| `[PLAY: x]` | `action_s: x` on the line **before** the action |
| `[PACE: x]` | `wps: x` on each line until the next mark |

`gap_after` is only for a technical gap you want to set by hand.
**A hero who tells the story and also speaks in it:** two speakers in `cast`, `narrator` and the name. The narrator gets `"same_voice_as": "<name>"`.

**Fixed names.** Their checker compares `hook_type`, `shape`, `twist_type`, `ending_type`, `tone`, `world_type` and `hero_type` with its own lists and prints the allowed words if one is unknown. They stand in their `../roblox-short-studio/references/story.md` (sections 2, 3, 4 and 6) and `../roblox-short-studio/references/worlds-cast.md`. They are not copied here, because a copy would go stale.

**Beat names:** hook, world, hero, want, complication, reversal, crisis, choice, payoff, button.

| Our structure | Their shape |
|---|---|
| 1 problem, attempts, solution | snowball · rising price |
| 2 flaw turns | broken rule · wrong enemy |
| 3 countdown | against the clock |
| 4 investigation | who is it |
| 5 quest or 11 head to head | two want one thing |
| hero is right from the start | the trick |
| roles change places | the swap |

| Our ending | Their ending |
|---|---|
| loop | loop into the first line |
| circle or mirror | words come literally true · places swapped |
| small thing solved last | comic button |
| last-word reveal | the door opens again · win at a price |
| picture | quiet last picture · reunion |

**What their checker insists on and a script often lacks:** `rule`, `twist` and `new_meaning` are never empty (a story without a twist still says what changes) · three different `new` entries on lines in the first 6 seconds · a question open at every second, the first one closed after 70 % · every line has `emotion` and `see` · speaker names in `lines` equal the keys in `cast`.

## Check
From the repository: `python3 .agents/skills/roblox-short-studio/tools/story_check.py videos/NAME/story.json .agents/skills/roblox-short-studio/db/productions.json`. 0 FAIL is required. A LOOK needs a decision and a reason. The tool checks form, it does not know whether a story is good.

**A FAIL that only a change of the approved script can remove:** do not change it quietly. Deliver the package with **BLOCKED** in the title, the checker's line, and two ways out with your recommendation (an exception by the owner, or a new version that needs a new yes).

## After the video
A lesson for every kind of video: `learn.py add ...`. Only for Roblox videos: the same with `scope=roblox`.
