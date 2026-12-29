# Workflow: ideas

Goal: one idea worth weeks of work, not ten nice ones.

## 1. Collect: 8 or more, from different directions
Use at least four of these starting points, so the ideas do not all come from the same corner.

| Direction | Question |
|---|---|
| Everyday made strange | What does everybody do daily that would be absurd with one change? |
| Contradiction | What is true although it should not be? |
| Cost | Who pays a price nobody talks about? |
| Wrong belief | What does this audience believe that is false or half true? |
| Smallest scale | One person, one object, one hour of the big topic? |
| Reversal | What if the harmful thing helps, or the helper harms? |
| Limit | What happens with only one try, one minute, one tool? |
| Unfinished | What does nobody know for certain? |
| Own experience | What did the creator live through, break, find out? |
| Combination | Two things from different worlds that explain each other? |

The first idea that comes to you came to others too. Go on until at least two surprise you.

## 2. Write each in one line
Fiction: *[person with a flaw] must [deed] before [limit], or [loss].*
Non-fiction: *Why / how [concrete thing] although [expectation], and what that means for [viewer].*
Challenge: *Can [who] reach [goal] with [limit], when [what gets in the way]?*

## 3. Score, 0 to 2 each

| | 0 | 1 | 2 |
|---|---|---|---|
| **Instant** | needs explaining | one sentence plus context | a stranger gets it at once |
| **Question** | "aha" | "interesting" | "and then? / why?" |
| **Matters** | to nobody in particular | to some | someone can lose something, or it touches the viewer |
| **Showable** | talking only | some pictures | the first picture alone tells it |
| **Fresh** | seen often | known, with a new angle | the closest known version is clearly different |
| **Ending** | none | an end | an end people would retell |

For rule-based story Shorts use the score in `techniques/roblox-story-shorts.md` section 2 *instead* of this one, not both. If the production system brings its own test, use that.

**Same score for all?** Then the score has not decided anything. Write the first line and the last line of each and compare in pairs: which one would a stranger rather keep watching?

Keep ideas with **8 of 12 or more** and no zero. Everything below: change it or drop it.

## 4. Look for the nearest relative
Search, or recall honestly, the three closest existing videos for the *underlying* idea, not only the title. New names on a known plot are still a copy. If close ones exist, change the **mechanism, limit or point of view**, not the decoration. No search possible? Say "not searched".

## 5. Develop three
For each of the best three:
```
WORKING TITLE   :
FIRST LINE      :
FIRST PICTURE   :
QUESTION        :
WHO CAN LOSE WHAT / WHY IT MATTERS, and at which second we know it :
TURN            :
LAST LINE       :
WHY THIS AUDIENCE :
WEAKEST POINT   :
```
The three must differ in *kind*, not in decoration.

**Mould check.** Strip names and places and write the skeleton of each: who, with whom, what goes wrong, how it ends. Typical moulds: a place with one odd rule · a child and an older or helpless person · somebody regrets being too busy · the first line returns as the last. One of them is fine. Three in one story, or the same skeleton in two of your ideas, or in the creator's last videos: change the relationship, the kind of ending or the feeling. Each such story is charming alone and predictable as a series.

## 5b. One pitch of three: get away from the average
On trial since 2026-12-29. The idea comes from the free skill `mankidev/antialgorithm` (MIT), written here in our words; nothing of it is installed. Every round of three pitches: **two the normal way, one this way.**
1. Say the obvious pitch for this request in one line. Do not use it.
2. Vague request? Pick one of each, at random, not by taste:
   `python3 -c "import random as r;[print(r.choice(x.split(','))) for x in ('follow,hide,repair,swap,borrow,listen,balance,bargain,wait,rescue,lose,copy','only one try,it gets worse if you wait,half is controlled by someone else,all is borrowed,it works in one place only,two rules fight,the reward is also the cost,it must be silent','a deadline,a rival,a debt,weather,a changing rule,a promise,a rumor,running out of space')]"`
3. Move away for a reason from **this** story, never just strange or the opposite of the obvious. It still follows every story rule and safety rule.
4. Check: would it fit any other video? Would most people make it first? Can one sentence say why it fits here?
5. Mix the three in random order and **do not say which is which until he has picked.** Then say it and count it (from this skill's folder):
   `python3 tools/pitch.py pick "NAME" skill` (or `normal`, `both`)
   After upload: `python3 tools/pitch.py result "NAME" "views, chose to watch, average watched"`
6. `python3 tools/pitch.py` shows the count. Tell him the count with every pick. After 5 real videos, ask whether to keep this step.

## 6. Recommend one
Say which, why, and what speaks against it. If the user is there, they pick. Their pick beats every score.
