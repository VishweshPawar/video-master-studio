# Story: concept, hook, structure, script

Story comes first: a weak one cannot be rescued by pictures. Do not start voice or pictures before gate 1 passes.
Contents: 1 Audience · 2 Concept · 3 Hooks · 4 Structure · 5 Keeping people watching · 6 Twists and payoffs · 7 Order of telling · 8 Script · 9 Dialogue · 10 Fixes

## 1. Audience and promise
Write three lines before anything else:
- **Who:** default is 9 to 16, watching alone on a phone, often with a parent near. An adult must not be bored.
- **Promise:** the one feeling this video sells (wonder, dread, laughing at a family, being proud of someone small). One, not three.
- **Send test:** "You have to see the one where ___." If the blank is only the rule, the concept is not finished. It must contain a person and what they did.

Not for children, so not in our videos: anyone held under water or choking, dares that can be copied at home, burns, begging, cruelty as the joke, self-harm. Danger is fine when it is fantastic, short and not a recipe.

## 2. Concept
**Ten premises, then choose.** Each in this form:
`[Person with a flaw] must [do something concrete] in [place that causes the problem], but [the thing they believe is wrong].`

1. Write ten. Throw away the first three: everybody has them.
2. Score the rest with the first five tests below (0 to 2 each). Keep the best two.
3. **Search these two** in three wordings on Shorts and the web: the rule, the solution, the ending. Write down the three closest and give the points for *Fresh*.
   - Rule taken, twist free: allowed, but only with a new relationship and a new place.
   - Rule and twist taken: drop it. New names on a known plot are a copy.
   - More than five videos with the rule and most under about 5,000 views: the rule adds nothing. The person must carry it.
4. Take the best one at 9 or more of 12, otherwise write ten new ones.

| Test | 0 | 2 |
|---|---|---|
| Picture | needs a sentence to explain | one frozen frame makes you ask a question |
| Person | "a boy" | a flaw that will cause the trouble |
| Loss | "the town is in danger" | one named person or thing, visible on screen |
| Turn | the hero wins | what we believed at the start becomes wrong |
| Only here | could happen in any street | remove the world and there is no story |
| Fresh | seen it | no close match in three searches |

**`tone`:** funny · eerie · tender · adventurous · sad · triumphant · absurd
Never the same tone twice in a row. These tests lean towards "young person with a flaw learns something and it ends warmly". That is a good story, not the only one. Every second video must be something else: a clever hero who is right from the start, a flaw that wins and is funny, two people who are both right, a mystery, an ending with a shiver. `examples/` shows the warm kind, so do not make another impatient child with an old person and a gentle giant. Three premises of another kind (ours, not searched yet):
- *funny, the trick:* pirates rob a shop under a balloon town. Mrs. Dobbin, 70, keeps selling them heavier bargains. When they want to flee, their balloon does not lift. She was right from the start.
- *eerie, who is it:* a farmer lives alone on the moon and finds one more line of footprints every morning, all leading to the door. They are the farmer's own, one day early.
- *triumphant, two want one thing:* two keepers of a lamp under the sea. One keeps it on for the lost, the other wants it off, because something big swims to light. Both are right.

**A strange rule is not a story.** It is the door. The story is what one person does because of it.
Searched 27 Dec 2026: "sunlight sold in jars" and "secrets make you float" already had dozens of near-identical Shorts, most of them with 1,000 to 3,000 views.

## 2b. He picks the story (added 27 Dec 2026, after he called a gate-passing story and hook bad)
Before any script, voice or picture, send **three pitches** and stop. Each is at most four lines:
- the first line, exactly as it will be heard
- who can lose what, visible in the first 3 seconds
- what goes wrong within 10 seconds
- how it ends

One of the three is made the anti-average way, hidden until he picks, then counted: `video-master` `workflows/ideation.md` section 5b.
Make them really different (other hero, other danger, other tone). Say which you would pick and why, in one line. Only his choice starts production. No good one: three new ones, not a polish.
A hook that sounds like a small oddity (a miscount, a quaint habit) with nobody in danger is too weak for him. That is our reading of one verdict, so keep testing it against what he picks and record it with `learn.py`.

## 3. Hooks
A hook is a **picture plus a line plus a missing piece**. It has to make one precise question appear in the viewer's head. "What is going on?" is not precise. "Why never the last page?" is.

**Write eight hooks from at least five families.** Never use the family of the last three videos (see `db/productions.json`). The family name goes into `hook_type`, in small letters. A bare rule about everybody ("In this town, every lie...") is called `rule of the town` and is the most used of all. The examples are ours: use the mechanism, not the sentence.

| # | Family | Example | Question it plants | First picture | Avoid when |
|---|---|---|---|---|---|
| 1 | Rule, then someone breaks it | "Nobody on the night ferry counts the passengers. My brother counted." | How many were there? | a small hand pointing, lips moving, everyone else looking down | the break is only disobedience |
| 2 | Impossible habit told as normal | "Every night, my grandpa reads the sea a bedtime story." | Why does it need one? | a wave with its chin on an armchair | nothing in it can go wrong |
| 3 | Wrong number | "We built eleven scarecrows. This morning there were twelve." | Who is the twelfth? | slow count along a field, one is breathing | the number has no owner |
| 4 | Too late already | "This is me, four minutes before I give the moon back." | Why give it back? | a girl on a roof with the moon in a wheelbarrow | the clip tells the ending |
| 5 | First day at an odd job | "On my first day as a cloud shepherd they gave me a whistle and a goodbye card." | What happens to shepherds? | a card signed by everyone | the job is only funny |
| 6 | The bargain | "The dragon offered my mum a fair price for my name." | Will she sell? | coins on a kitchen table, a claw pushing them | nobody is tempted |
| 7 | Thing with an opinion | "The lift in our building only stops where somebody is sorry." | Why did it stop at ours? | doors open, the whole family looks at the floor | the thing is just a gadget |
| 8 | One of us | "One of the six people at this table is made of snow. Dinner is soup." | Who? | steam, six faces, one drop falling | you cannot plant two fair clues |
| 9 | Not enough places | "The balloon carries five. We are six, and the dog is already sitting down." | Who stays? | a dog, very calm, wearing the seat belt | the answer is obvious |
| 10 | Silent contradiction | *(1.5 s no words)* a deep-sea diver walks into a bakery and water pours out of her helmet. "She comes every Tuesday. We don't ask." | Who is she? | as written | the picture needs a caption |
| 11 | Misread sign | "Everyone waves at the man on the hill. He isn't waving. He's warning us." | About what? | wave, wave, then his face | the danger is vague |
| 12 | Confession | "I'm the reason our school has no floor on Thursdays." | What did you do? | children walking on ladders, one looks guilty | the narrator is not to blame |
| 13 | Failed on purpose | "My gran has failed the lighthouse exam forty times. On purpose." | What happens if she passes? | she ticks the wrong box and smiles | the reason is weak |
| 14 | Wrong person chosen | "The sword chose a hero. It chose the lady who came to fix the roof." | Can she do it? | sword stuck in a toolbox | the chosen one is secretly special |
| 15 | Instruction from someone gone | "Grandad left me a key, a map and a note: don't feed him after I'm gone." | Feed whom? | a full bowl by a locked door | the note explains itself |
| 16 | Missing reaction | "A whale fell out of the sky. Only the baker kept working." | What does the baker know? | flour, shadow, a hand that does not stop | nobody follows up |
| 17 | Chase turned round | "We ran from the giant for six years. Today he shouted: you dropped something." | What did we drop? | a huge finger and thumb holding a tiny shoe | the giant turns out bad after all |
| 18 | Two versions | "My sister says the dragon saved us. The dragon says it was my sister." | Which one is lying, and why? | the same fire twice, two different heroes | the truth is boring |

**Choose.** 0 to 2 each, take the best at 8 or more of 10:
1. Works with the sound off. 2. The question is there within 2 seconds (say it in one sentence). 3. A person has something to lose. 4. I could not guess the next line. 5. **The answer to the question is the ending**, not the middle.

**Kill at once:** greeting, name first, "imagine", empty landscape, logo, a line that could open any other video, a danger that never comes.

**First six seconds**
- 0.0 s voice and movement already running. The impossible thing and a face are in the first frame.
- First line at most 14 words.
- Three new facts by 6 s, each with its own picture.
- By 8 s we know who it happens to. By 15 s we know what can be lost.
- "In this town..." is allowed at most once in four videos. It is the most crowded opening in the genre.

## 4. Structure
Pick a **shape** first, then place beats. Do not use a shape twice in a row (`shape` in story.json).

| Shape | Engine | Good for |
|---|---|---|
| Broken rule | breaking it seems harmless, then the reason for the rule arrives | wonder, dread |
| Wrong enemy | every defence makes it worse, because it is not attacking | tenderness with danger |
| Rising price | the gift works, each use costs something dearer | powers, bargains |
| Two want one thing | both are right, only one can have it | rivals, siblings, comedy |
| Who is it | closed place, few faces, clues in plain sight | mystery |
| Snowball | one small lie or mistake grows until it needs a crane | comedy |
| Against the clock | a visible number falls to zero | adventure |
| The swap | hero gets the villain's place and sees why | twist endings |
| The trick | hero is right from the start, everyone laughs, the plan is shown only at the end | clever heroes, comedy |

**Beats** (share of the running time; a guide, not a law: a story may leave one out if it works better without, and the checker then only asks why)

| Beat | When | Must do |
|---|---|---|
| Hook | 0-2 % | picture, line, question |
| World and rule | to 12 % | the rule happens to somebody. Never explained in the air |
| Hero | 6-25 % | seen doing the flaw, not described |
| Want | 10-30 % | something you could film |
| First plants | before 35 % | hidden in a joke, a prop or a number |
| Complication 1 | 20-40 % | caused by the hero |
| Complication 2 | 35-55 % | the clever fix fails and costs something |
| Reversal | 45-70 % | the problem is not what we thought |
| Crisis | 55-80 % | the person who can be lost, zero seconds left |
| Choice | 65-88 % | hero does the opposite of the flaw |
| Payoff | 75-95 % | solution uses only things we have already seen |
| Button | last 3-8 s | one new image that is funny or gives a shiver, then out at once. Either it runs into frame one or it is a closed last picture. Not a loop every time |

**Escalate by kind, not by size:** embarrassing, then costly, then somebody else pays, then it cannot be undone. A bigger monster is not escalation.
**Connect beats with "but" and "so".** Every "and then" is a cut or a missing cause.

## 5. Keeping people watching
1. **Question chain.** At every second at least one question is open. Open the next one *before* closing the last. Write each with the line that opens it and the line that closes it.
2. **Main question** stays open past 70 %.
3. **Something new at least every 5 s:** a fact, face, place, joke, sound, rule or picture. A new camera angle does not count.
4. **Small reward every 10 to 15 s.** Only teasing makes people leave.
5. **A number or object that shows the stakes** and is visible again and again (steps to the sea, a counter over a head, flames left in a lantern). Change it only at turning points. Both strong reference videos have one.
6. **Let the viewer do the sum.** "The lantern burns nine minutes. The tunnel takes ten."
7. **Speed contrast.** Fast talk, then one place where the words almost stop. The stop belongs to the crisis or the feeling.
8. **Check 25, 50 and 75 %.** Cover the rest and ask: would I stay for the next ten seconds, and for which question?
9. Finish the story. A "part two" may open a new question, never sell the old one.

Nobody here can predict retention. These are bets. Real answers come from the channel's own curve.

## 6. Twists and payoffs
**Fair-play test, all four:** (a) two clues were on screen before; (b) nobody guesses it from the first one; (c) it changes the meaning of a scene we already saw; (d) you can say it in one sentence: *Before we thought ___, after we know ___.*

| Twist | Before / after |
|---|---|
| Threat is grief | it comes to hurt us / it comes to not be alone |
| Helper pays | the gift is free / somebody has been paying for it |
| Guard faces the other way | the wall keeps them out / it keeps us in |
| The failure was the job | he is bad at it / he does it badly to protect us |
| Narrator is the cause | something did this / I did |
| Hero becomes the feared one | I beat him / I replaced him |
| Same sentence, new meaning | words we heard early are literally true |
| The weak thing was holding it all | remove the squeaky chair, the house falls |
| They knew all along | we hid it from her / she was hiding that she knew |
| Role swap | I look after him / he has been looking after me |
| Narrator is the missing one | somebody is missing / it is me they are waiting for |

**`ending_type`:** loop into the first line · words come literally true · comic button · the door opens again · win at a price · places swapped · question to the viewer · reunion · quiet last picture

**Payoffs that feel earned:** the exact wording of the rule or a sentence · a prop used for something else · a number that finally reaches its value · a gesture repeated with the opposite meaning · a running joke that becomes serious the third time.
At least **two plants**, each at least a fifth of the running time before its payoff. Plant while the viewer is laughing or looking at something else. Show it again once, in passing.
**Never:** luck, a new power, a stranger who helps, "it was a dream", a speech about the lesson.
**Win at a price.** Something is different or lost at the end. Free wins are forgotten.

## 7. Order of telling
Straight order is the default. Break it only if this test is passed: *tell it straight aloud. If it gets worse, keep the broken order. If it is only less fancy, go straight.*

| Tool | Use it when | Rule |
|---|---|---|
| One frame of the future first | the set-up is quiet | show the trouble, never the outcome. Do not say "earlier that day"; let the picture show it |
| Second look | the twist changes an old scene | replay at most 2 s, same framing, one new detail |
| Two threads | they collide | one colour and sound each, at most three switches |
| Backwards steps | the question is "how did it come to this?" | four steps at most, each opens with an object from the next |
| Unreliable narrator | picture and words disagree | the picture never lies |

## 8. Script
**Word budget.** Speech speed over the *whole* video, silences included: **aim at 3.0 to 3.4 words a second** (1.25 x normal, `craft.md` in `video-master`), 3.5 at most (`story_check.py` and `pace.py` use the same limits from `config/approved.json`). A fast comedy may go higher when he says yes to it. Both finished videos had 2.5 and felt slow. Hits lie between 3.0 and 4.6.

| Length | Words | Shots |
|---|---|---|
| 45 s | 135-155 | 24-32 |
| 65 s | 195-220 | 35-45 |
| 90 s | 270-305 | 48-62 |
| 120 s | 360-410 | 62-80 |

- First two thirds 3.4 to 4.6 words a second in the lines. Crisis 1.5 to 2.8, filled with action, not with emptiness.
- Slow result? In this order: **take out empty words, record a faster and livelier take, shorten gaps, add an event. Stretching the finished file comes last** (at most 1.12x). Count the pauses inside lines too: Nine was silent for 25 of its 102 s.
- Average sentence 4 to 9 words. None over 18.
- **Every line does two jobs** out of four: moves the plot, shows character, is funny, plants something.
- **Say what the picture cannot show.** Picture: she is crying. Line: "It was warm." Not: "She was sad."
- Odd exact things beat adjectives: "page nine", "forty times", "the squeaky chair".
- A ten-year-old hears it once. One meaning per sentence, no "which", no name that is hard to say.
- Do not name the feeling. Do not explain the joke. Do not say the lesson.
- Read it aloud with a stopwatch, acting. Every place where you hurry or yawn is a rewrite.
- **Logic pass** before the gate. Go through the lines four times: *time* (sun, nights, countdown), *place* (who is where, how far away), *knowledge* (who knows what, and since when), *hands* (who holds what). Most plot holes sit there and no tool finds them.

**Every line is a record** in `story.json`. Copy `examples/story.json` as the template, then run `python3 tools/story_check.py story.json db/productions.json`.

| Field | Meaning |
|---|---|
| `id, speaker, text, beat, emotion, see` | always. `beat`: hook, world, hero, want, complication, reversal, crisis, choice, payoff, button. `see`: the picture |
| `new` | what is new for the viewer in this line. Leave it out if nothing is |
| `wps` | words a second you want from the actor |
| `pause`, `action_s` | chosen silence before the line, wordless action after it (seconds) |
| `do`, `stress`, `level` | the direction card: verb and to whom, the one stressed word, strength 0 to 1. They reach the voice tool |
| top of the file | `target_s` (planned length), `world_type`, `hook_type`, `shape`, `twist_type`, `ending_type`, `tone`, `hero_type`: only the fixed names, `cast` with a voice description for every speaker |
| `gap_after` | gap to the next line in seconds. Without it `to_studio.py` sets one from what happens next |

## 9. Dialogue
- At least two people besides the narrator speak. Give them the turning points, not the information. In reference 2 only 5 % of the words are spoken by characters, but nearly every one is a turn ("Count for me." "Please.").
- Everybody wants something in every line. Two people who agree is a cut.
- **Cover the names:** can you still tell who speaks? Give each a habit: counts in threes, answers a question with a question, never finishes, says the polite version of something rude.
- Under pressure people talk about something else. "Did you lock the door?" can mean "I am scared."
- One line of at most four words should be good enough to quote.
- Children sound like children: exact, unfair, funny. Never small professors.

## 10. When it does not work

| Symptom | Usual cause | Fix |
|---|---|---|
| Nice but flat | nobody can lose anything | name the person, put them in the danger |
| Predictable | the first idea was kept | ask "what would make this exactly wrong?" at the reversal |
| Confusing | two rules | delete one rule and everything that needs it |
| Slow middle | two complications of the same kind | swap one for a cost or a betrayal |
| Twist feels random | no plants | plant twice, once in the first fifth |
| Twist seen early | the plant looks like a plant | hide it in a joke or make it useful for something else first |
| Ending weak | the problem was solved, the flaw was not tested | make the solution impossible without the opposite of the flaw |
| Feels like the last one | same hook family, same place or same ending | look at `db/productions.json`, change two of the three |
