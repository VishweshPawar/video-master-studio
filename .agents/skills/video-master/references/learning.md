# Learning without getting worse

## The loop
1 make -> 2 independent review -> 3 owner's words and channel numbers -> 4 find the root cause -> 5 does it matter to viewers? -> 6 write the row -> 7 rule or check -> 8 try the change on the benchmark -> 9 compare with the approved version -> 10 approve or drop -> 11 commit, and read it at the next start.

## Where things are kept (`db/`, one short row each)
| Table | Holds |
|---|---|
| `mistakes` | what broke, root cause, rule, **the check that finds it by itself**, level, status |
| `experiments` | question, baseline, change, result, adopted or rejected |
| `research` | finding, source, date, kind, confidence, how we use it |
| `decisions` | what is in force and why, who decided |
| `reviews` | gate, round, score, findings, what the owner said later |
| `productions` | every video with its numbers (`scope=roblox` for Roblox) |

`tools/learn.py` adds, finds, updates and checks rows (`--help`). This skill holds what is true for every video; `scope=roblox` puts a row into the Roblox maker. **Never leave a lesson only in the chat.**

## What becomes a rule
- The owner's words, channel numbers, or the same finding in two independent places. One reviewer's taste, one comment or one video is a hint: put it under `experiments` or `research`.
- The same mistake twice: `learn.py recur`. The rule was too weak, so **build a check**; another sentence does not help.
- Each new rule replaces or sharpens an old one. A skill file that grows is a warning sign. Retired rules leave the text and stay in the database.
- `fixed` only with evidence from a finished video or a test.

## Evidence
Strongest first: owner's words -> our channel's numbers -> measured on several hits (say how many) -> official documentation -> what creators say -> our guess.
`kind`: verified · repeated pattern · hypothesis · opinion · owner · unverified. Measured numbers of a format are old after two months.

## Quality lock: changing a proven setting
Approved settings are in `config/approved.json` of the repo. Nobody edits that file by hand.
```
quality_lock.py propose voice.pace_max=1.5 --reason "..."     # proposal, nothing changes yet
quality_lock.py test C01                                      # all regression tests with the proposal
quality_lock.py approve C01 --gain "what the comparison showed"
quality_lock.py rollback 3.0.0 --reason "..."
```
- No gain for the viewer, no change. A proposal that loosens a quality limit needs the owner's words.
- Changed code instead of a setting: run `tests/run_all.sh`, look at `tests/out/compare.jpg` (above = approved, below = new). Wanted improvement: `tests/regress.py --accept "what got better"`. A better picture need not be identical; a worse one is not accepted.
- A changed check must still fail on a planted fault (`tests/faults.mjs`).
- Every release is a commit listed in `docs/RELEASE.md`, and a tag where tags can be pushed. Going back: the table there.
