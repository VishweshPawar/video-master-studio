# Examples: the humanizer, before and after

Tested 2026-12-27. Drafts 1 to 4 were written by another company's small model from a one-line request, draft 5 is a deliberately stiff text plus three voice samples. A fresh AI humanized them with `workflows/humanizing.md`. A second fresh AI compared both versions without knowing which was which.

| Mark out of 10 | 1 Roblox Short | 2 Ghost story | 3 Documentary | 4 Gaming | 5 Creator voice |
|---|---|---|---|---|---|
| Speaks easily | 6.5 → **8** | 6.5 → **8** | 6 → **8** | 6 → **8** | 4.5 → **8.5** |
| Sentences vary | 5 → **7.5** | 6 → **7.5** | 6 → **7.5** | 6 → **7.5** | 4 → **8** |
| Somebody talking to somebody | 5 → **7.5** | 5 → **8** | 5 → **7.5** | 6 → **8** | 2 → **8.5** |
| Dialogue | 4.5 → **5.5** | 6 → 6 | | | |
| A recognisable person | 4 → **7** | 4.5 → **8** | 4 → **7** | 4.5 → **7** | 1 → **7** |
| Story strength | 6 → **6.5** | 7 → **7.5** | 6.5 → **7** | 6 → **6.5** | 3.5 → **6** |
| **Preferred the new version, how sure** | 77 % | 77 % | 73 % | 71 % | 95 % |

**Read this honestly:** all five were preferred and no story got weaker, but the judge's average for the new versions is about 7.5, not the 8 this skill asks for. The AI that did the work had given itself 8.2 to 9.1. One reader on paper, nobody heard a voice. Nothing here says a text is human-written or passes a detector, that was not tested and is not the aim.

## 1. Roblox story Short
> **Before:** When her battery hit zero… I thought she was gone forever. But then… something impossible happened. She didn't run out of battery. She became the power source.

> **After:** Zero. *(heartbeat alone)* I thought that was it. I thought I didn't have a sister any more. *(the wings arrive with no words)* They came back. Every one she ever plugged into.

Better: a sibling speaks, not a trailer. The picture does the announcing.
**Went wrong:** the last line now tells a *different event* (the helped people return, before she became the source). That is a rewrite, not a new wording. The rule was added afterwards. The sister's line also became harder to say: "What's mine for, if it only ever stays on me?"

## 2. Fiction, ghost story
> **Before:** It brings canned food, fresh water, and isolation. But yesterday, it brought something impossible. A letter. The handwriting belonged to my younger brother, Julian. … Which wouldn't be strange... except Julian died two years ago.

> **After:** The supply boat comes once a month with cans, fresh water, and a satchel of damp bills. Yesterday there was a letter in with them that had no business being there. White. No postmark. And I knew the writing. It was Julian's. My younger brother. … Now, Julian has been dead two years.

Better: the damp bills make the bone-dry letter frightening, and a man with a grudge against the sea tells it.
**The old version did better:** "except Julian died two years ago" hits harder. And "three goes" is British, the keeper sits off Maine.

## 3. Documentary
> **Before:** But back then, this botanical glitch made certain bulbs incredibly rare. And in economics, scarcity drives desire.

> **After:** So the flower they prized most was, really, a sick one. Those bulbs were rare, and you couldn't just order more. Which, of course, made people want them more.

Better: explains instead of declaiming. Ten doubtful claims got a `[VERIFY]`, none was quietly softened into a fact.
**Went wrong:** the first sentence now gives the surprise away, the old one held the word "tulip" back. "Trading their homes" became "putting up their homes", which means something else.

## 4. Gaming commentary
> **Before:** Finally, there's the sheer verticality of expectation. Game developers stack the front of their games with their absolute best tricks.

> **After:** Then there's how big they make it all feel. Developers stack the front of the game with their very best tricks.

> **Before:** When you find a rusty iron sword or a slightly warmer pair of leather pants, you treat it like a holy relic.

> **After:** You find a rusty iron sword, or a pair of leather pants that are *slightly* warmer than your other pants, and you treat them like holy relics.

Better: like a friend who kept those pants. **Left as it was:** the argument itself is the usual one. A humanizer cannot repair a thin idea, `workflows/critique.md` has to.

## 5. In the creator's voice, "and add a story from my childhood"
> **Before:** It is important to consider several factors before making a decision. First, check whether your phone still receives security updates. If it does not, a new battery will not solve the underlying problem.

> **After:** Before you spend anything, though, two checks. One. Is your phone still getting security updates? Because if it isn't, a new battery won't fix that. You've just got an unsupported phone that can now be unsupported all day long.

> **The childhood story:** `[NOTE: creator, your childhood story goes here. A true one, told the way you'd tell it, about 20 to 30 seconds. ... What was it, who had a go at it, and what happened?]`

Right: **no childhood was invented**, although the request asked for one and no true one was supplied.
**Only 7 for "this creator":** the last line copies the build of a sample sentence ("I'm not saying ... I'm saying ..."), and the price, object or small disaster that is in every sample is missing.
