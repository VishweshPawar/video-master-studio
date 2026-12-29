# Workflow: develop, outline, write

## 1. Develop (sentences, no prose yet)
From `knowledge/story-engine.md` section 1: question, obstacle, cost, change, promise, last line. Pick a structure and say in one clause why. Pick the hook (`knowledge/hooks.md`). Decide **who is telling this**: the five-line voice card from `workflows/humanizing.md` section 2. A voice cannot be sprayed on afterwards.

## 2. Outline
One row per beat:

`# | seconds | what happens or is argued | so / but | question open → closed | new thing | picture | words`

Check before writing a single line of script:
- [ ] The loss test of `knowledge/hooks.md` is passed by second 5 (Short) or 30 (long)
- [ ] No beat hangs on "and then"
- [ ] Something big happens around the middle, the strongest thing in the last third
- [ ] Everything needed for the end is planted, nothing is explained before it is needed
- [ ] Words add up to the budget in `knowledge/retention.md` section 5
- [ ] Pictures are possible with the available material

A weak outline never becomes a strong script. Fix it here, where it costs a sentence.

## 3. Write the first draft in one go
Write as the person on the voice card talks to one listener. Then cut 10 to 15 per cent.

**Sound of speech**
- Short main clauses. One thought per sentence. Vary: long, long, short.
- Strong verbs, concrete nouns, exact numbers. "Three hundred steps left", not "not much left".
- Put the important word at the end of the sentence.
- Contractions and everyday words, unless the voice asks otherwise.
- Why scripts sound artificial, and the cure: `workflows/humanizing.md` sections 3 to 5. Read them once before a first draft, so there is less to repair.

**Voice and picture share the work**
- Picture: what happens. Voice: what cannot be seen (thought, time, reason, number).
- Cut a sentence if the picture says it. Cut a picture note if it only repeats the sentence.
- Plan silence. Write it in.

## 4. Standard form of a script
Plain text, readable by people, by any AI and by `tools/script_check.py`.

```
TITLE: The Lamp Thief
CONTAINER: short
GENRE: fiction
TARGET: 60
PACE: 3.1

## Hook
NARRATOR: Every night, one lamp in our street goes out.
[SEE: Dusk, a row of lamps. One goes dark, and a small hand pulls back.]
MIRA: That was ours!
[SFX: click, then crickets]
[PAUSE: 0.5]

## Trouble
NARRATOR: In 1919 the street had forty lamps.
[SOURCE: city archive, lamp register 1919]
```

- `##` starts a part. `NAME:` in capitals before every spoken line; a line without a name belongs to the last speaker.
- Everything in `[ ]` is not spoken: `SEE`, `SFX`, `MUSIC`, `TEXT` (on-screen words), `PAUSE` (seconds of planned silence), `PLAY` (seconds of wordless action, footage or gameplay), `PACE` (new spoken pace from here on), `SOURCE`, `VERIFY`, `NOTE`, `TONE`.
- At least one `[SEE]` for every change of picture that matters, not for every sentence.

## 5. Measure
`python3 tools/script_check.py script.md` counts words, time per part, first sentence, sentence rhythm, stock phrases and claims without a source. By hand: spoken words ÷ spoken pace, plus every `[PAUSE]` and `[PLAY]`. Normal breaths are already in the pace, so mark only silences you *want*. No Python: this sum is all that matters, the rest you see by reading.

## 6. Logic pass
Go through the lines four times, each time with one question. Most holes sit here, and no tool finds them.
- **Time:** how late is it, how long did it take, what does the clock say?
- **Place:** who is where, how far away, who can see whom?
- **Knowledge:** who knows what, and since when? In non-fiction: what did they know *then*?
- **Hands and rules:** who holds what? Does the rule apply to everybody, also to the person who breaks it? In non-fiction: does each conclusion follow, do the numbers agree with each other?

More than 10 per cent off the target? Change the content, not the pace. Then the story critique (`workflows/critique.md`), then the humanization audit (`workflows/humanizing.md` section 7).
