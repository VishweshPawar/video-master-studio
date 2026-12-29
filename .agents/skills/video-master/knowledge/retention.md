# Retention and audience psychology

Why people stay, where they leave, and the **only** place for pace and word budgets in this skill.

Labels: **[Y]** YouTube's own help pages · **[R]** published research · **[M]** counted on real videos, small samples · **[C]** craft habit, plausible, unproven. Nothing here is a law. Limits are starting points for a first draft.

## 1. The three reasons to stay

1. **An open question** they care about.
2. **Something new** arriving before the last thing gets old.
3. **Trust** that it will be paid. Every kept promise buys patience for the next one, every tease without payoff costs it.

When one is weak, strengthen the others. When all three rest, people leave.

## 2. Open questions

Keep a list while outlining: `question | opens at | closes at | who cares`.

- Always one **main** question from the hook to the last tenth.
- Under it, smaller questions that open and close on the way. **Open the next before you close the last.**
- More than two or three at once is confusion, not suspense.
- A question the viewer cannot do anything with ("what is number ten?") needs a reason to care. Tie it to a person, a danger or their own life.
- Teasers must be true and specific: "the fix was one line of code, and it was wrong" beats "wait until the end".

## 3. Where people leave, and what to do

**Shorts**

| Zone | Typical cause | Repair |
|---|---|---|
| 0-3 s | nothing happens, unclear picture | deed first, one subject, big |
| 3-10 s | background, second rule, names | trouble now, explanation inside it |
| Middle | same joke or same try again; no change of fortune | a different kind of beat, a loss, a number that moves |
| Before the end | it feels finished | cut everything after the payoff; hide the end until it lands |

**Long-form.** YouTube shows the intro (first 30 seconds), top moments, spikes and dips in its retention report. A spike can mean "great" *or* "unclear, had to rewatch". [Y]

| Zone | Typical cause | Repair |
|---|---|---|
| 0-30 s | not what the title promised, throat clearing | confirm the click, start inside the topic |
| 30-90 s | history lesson before the problem | first real answer or event before minute 1:30 |
| Every chapter change | a clean end is an exit | end chapters on the thing that makes the next one necessary |
| 40-60 % | the sag: question half answered, shape repeats | the biggest turn, a new question, or a change of place, form or voice |
| Last 10 % | "so, in conclusion" | payoff, last line, out |

## 4. Rhythm of newness

"New" is a fact, a turn, a place, a person, a number, a joke, a change of feeling, a new kind of picture. A cut to a similar picture is not new.

| | Something new at least every | Something big (turn, reveal, loss) at least every |
|---|---|---|
| Shorts, story or joke | 3 to 6 s | 10 to 14 s |
| Shorts, informational | 4 to 7 s | 12 to 18 s |
| Long-form | 15 to 25 s | 60 to 120 s |
| Calm, atmospheric or hard topics | slower on purpose; keep one line moving | when the mood needs it |

[C], except that ten story hits counted for one production system changed picture every 1.4 to 1.9 s. [M] The script does not need a new *idea* that often.

**Quiet before loud.** A peak is felt against the moment before it. Plan one still beat ahead of the strongest moment, and a breath after a hard idea.

## 5. Pace: a dial, not a number

**Two numbers, never mixed up**
- **Spoken pace** = words ÷ the time somebody is talking, normal breaths included. This is `PACE:` in a script.
- **Overall pace** = words ÷ the whole length, with silences, footage and wordless action. Studies and production systems usually mean this one.

Length = words ÷ spoken pace **+** planned silence and wordless stretches (`[PAUSE]`, `[PLAY]`). `tools/script_check.py` prints both.

### Step 1: a starting value for the spoken pace

| Kind | Start | Usual span |
|---|---|---|
| Joke, comic pile-up, under 45 s | 3.8 | 3.3-4.6 |
| Story Short with a plot | 3.2 | 2.6-3.8 |
| Quiet, eerie or tender story, any length | 2.3 | 1.8-2.8 |
| Informational Short | 3.0 | 2.6-3.5 |
| Education, long | 2.5 | 2.1-2.8 |
| Documentary, history, investigation, long | 2.3 | 1.9-2.6 |
| Commentary, essay, long | 2.7 | 2.4-3.1 |
| Gaming, challenge, entertainment, long | 2.9 | 2.4-3.6 |

Ordinary speech is about 2.5. The starts are craft habit [C]. They are first guesses for a word budget. Leave the span whenever you can say why.

**Why studies disagree and nobody is wrong.** One sample of story Shorts ran at 2.5 to 3.4 overall in the longer ones and up to 5 in the short jokes (20 videos, machine estimate). Another found 3.3 to 4.6, middle 4.2 (10 videos, counted). [M] Different lengths, different moods, different ways of counting. So there is no "right speed for Shorts": a two-minute story with danger and grief sits low, a 35-second gag sits high.

### Step 2: turn the dial for this video

| Slower, when | Faster, when |
|---|---|
| a new idea, a number or a rule has to be understood | the viewer knows this already |
| danger is close, someone grieves, a reveal lands | panic, pile-up of mishaps, list of failed tries |
| the picture carries information of its own | the picture is simple and clear |
| young children, learners, a second language | an expert or devoted audience |
| dry humour that needs a beat | silly humour that must not be thought about |
| hard words, names, foreign terms | short everyday words |

One reason moves the pace by about 0.2 to 0.4. Two or three reasons in the same direction add up; reasons in both directions mean the parts need **different** speeds.

### Step 3: a speed map instead of one speed
Give each part its own pace with `[PACE: 2.2]` in the script; it holds until the next one.
- Example, 60 s story: hook 3.4 · trouble 3.8 · crisis 2.4 with a silence · reveal 2.0 · last line 2.3.
- Example, 8-minute lesson: everyday example 2.8 · the difficult step 2.0, said twice in different words · recap in use 2.7.
- **Contrast is felt, the average is not.** If the fastest and slowest parts differ by less than about a quarter, ask whether that is wanted (calm films may want it).

### Step 4: check with ears, not with the table
Someone who does not know the script hears it once. They got lost: less in the sentence, then slower. They drifted off: cut words or add an event **before** speeding up. It sounds rushed although it is clear: longer silence at one place, not slower everywhere.

Later, the creator's own data and voice beat this page (`workflows/performance-learning.md`). **The Roblox maker has a fixed band** (`handoff/to-roblox.md`); it is not a rule for other videos.

### Word budgets
`words = (seconds − planned silence and wordless time) × spoken pace`. At the starting values and without long silences (that fits narration over pictures; **acted or animated stories need 15 to 30 per cent of the time without words**, so take that off first, and plan the whole to about 95 per cent of the target, because pictures always take longer than on paper):

| | 45 s | 60 s | 90 s | 6 min | 8 min | 10 min |
|---|---|---|---|---|---|---|
| Joke Short | 170 | | | | | |
| Story Short | 145 | 190 | 290 | | | |
| Quiet story | 105 | 140 | 205 | 830 | | |
| Informational Short | 135 | 180 | 270 | | | |
| Education | | | | 900 | 1,200 | 1,500 |
| Documentary | | | | 830 | 1,100 | 1,380 |
| Commentary | | | | 970 | 1,300 | 1,620 |
| Gaming | | | | 1,040 | 1,390 | 1,740 |

- Average sentence in story hits: 6 to 11 words. [M] Fast speech needs shorter ones.
- Do not pad to a length. If the story is done at 41 seconds, it is a 41-second video.

## 6. What the research supports

- **Curiosity peaks at a medium gap**: we know something and see what is missing. [R: Loewenstein 1994; Kang et al. 2009]
- **Suspense is uncertainty about something you expect; surprise is a belief that jumps.** Both need the viewer to hold a belief first. [R: Ely, Frankel & Kamenica 2015]
- **Interesting extras that do not serve the point make people learn less.** [R: Mayer's coherence principle, 18 of 19 tests] In teaching videos cut the fun fact that goes nowhere.
- **Say and show the same thing at the same moment**, and do not print the sentence you are speaking. [R: Mayer]
- **Naming the common misconception first** helped students learn physics more than a clear lecture alone. [R: Muller et al. 2008]
- **"Nobody watches more than six minutes" is not a rule.** It comes from online-course videos (Guo et al. 2014). A later study with other students found far longer watching. Length follows what the content can carry.

Common claims with no source we could check, so do not quote them as facts: "attention span is 8 seconds", "50 % always leave in 30 seconds", "a pattern interrupt every 5 seconds is required".

## 7. Not allowed

Fake cliffhangers, danger that never existed, "you won't believe number 7", hiding that the question has no answer, cruelty or panic as decoration. They may win a second and lose the viewer.
