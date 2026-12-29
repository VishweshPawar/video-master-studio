# Worlds, cast, costumes, assets, rights

Contents: 1 World test · 2 World builder · 3 World bank · 4 Cast · 5 Character bank · 6 Costume and silhouette · 7 Sets, props, light · 8 Rights and sources · 9 Costume ideas by role

## 1. World test (all five, or choose another world)
1. **One impossible thing**, sayable in 12 words. Everything else behaves normally.
2. **It causes the problem.** Take the world away and the story is gone.
3. **It has a price.** Somebody pays for it: a cost, a job, a rule at school.
4. **It is visible on people**, not only on the horizon: a tool on every belt, a mark on every door, a habit in every hand.
5. **You can point the camera at it now.** Five pictures no other place could give you.

**The default place of this genre is a sunny town street.** At most one video in four may use it, and then something must be badly wrong with it.

## 2. World builder
Take one from each column, then throw the dice again until two of them fight.

| Place | Where the oddness comes from | Everyday job | Condition |
|---|---|---|---|
| sea floor under glass, tide island, wreck | somebody huge is asleep | repairs it | it is running out |
| moon valley, crater farm, dark side | it must be fed or paid | delivers it | only at night |
| balloon chain, cloud pasture, hanging bridges | words or feelings have weight | teaches children about it | one day a year |
| inside something alive, on a dragon's back | time runs unevenly here | guards the door | the first winter |
| night train, lift, ferry, lighthouse | copies, reflections, echoes | cooks for everyone | strangers arrive today |
| under the stage, behind the painting | names have power | keeps the list | the rule changed last night |

**World card** (fill in, one screen long): rule · what it costs · three habits people have because of it · what children play · what is forbidden and who says so · five pictures · one sound only this place has · two colours and one light · 3 to 6 sets, with the set where the ending happens shown in the first third.

Show rules through **consequences**: "Since then, our postman wears a helmet" says more than three lines of explanation.

## 3. World bank (own ideas; search each one again before use, they go stale)

| World | Rule | Conflict | Look and sound |
|---|---|---|---|
| Counterweight | a city hangs as two platforms on one cable; what one side gains, the other lifts | reaching the sun means sinking someone | rust and gold, light that moves with height, creaking cable |
| The Ink Run | letters to sea-floor homes dissolve 100 breaths after leaving the sub | some letters should not arrive | teal, yellow portholes, sonar |
| The Weather Works | all weather comes from one old machine and its night shift | a private feeling near the intake becomes public weather | copper, sky blue, wheezes |
| Carriage Seven | at each stop the train loses the carriage nobody cares about any more | a friend sits in the last one | bottle green, wheel rhythm that loses a beat |
| The Oven Nest | dragon eggs hatch in a bread oven while someone tells the truth | the baker has a big lie | ember light from below, tapping shells |
| Roll-Over Season | farmers live on a dragon that turns over once a year | it turns early, only one side stays up | moss, slate, slow breathing under everything |
| Fogline Station | in the fog, what you name aloud becomes solid | one careless word will not leave | white, one red lamp, dampened sound |
| Dream Repairs | a night crew mends broken dreams before the sleeper wakes | the quick fix removes the sad part she needs | lilac and navy, stage lamps, slowing music box |
| One Step Ahead | on the salt flat your reflection moves a few seconds early | one reflection stops and will not go on | pink-white, footsteps heard early |
| The Scrap Orchard | old robots are planted and grow one fruit from their best memory | harvest feeds the station and ends the robot | leaf green on white, soft motors |
| Rain Rights | clouds are herded like sheep, rain is sold by the bucket | the biggest cloud chooses one child | cream, storm purple, bleating thunder |
| The Last Reader | the sea must be read a story each night | see `examples/` | night blue, one lamp, a post with a number |
| Night Farm | on the far side of the moon, farmers grow darkness and ship it down so that Earth can sleep | the farmer's child is afraid of the dark and hides the seeds | grey and violet rows, one blue planet, hollow clicks |
| Ballast Street | a street of houses hangs under balloons; every evening each family throws one thing out to stay up | tonight there is only one thing left that weighs enough | striped cloth, evening pink, burners roaring, rope creak |

Dropped after a search on 27 Dec 2026, too many copies: sunlight in jars, secrets that make you float, lies that change your size.

**`world_type`:** small town · under water · coast or island · moon or space · sky · inside or on a creature · travelling · workshop or factory · wild land · fantasy kingdom · one house · school

## 4. Cast
**Three people carry a short.** Hero, the one who can be lost, the one who stands in the way. Everybody else is one clear joke or one clear fact.

Each main character needs, in one line each:
`want · flaw that causes the trouble · contradiction · what the hands do · a speech habit · one thing only they wear`

- **Contradiction makes them alive:** fearless on water, scared of the phone. Two adjectives that agree ("kind and gentle") make a doll.
- **Show the flaw in an action** before anybody names it.
- **The one who stands in the way is right** from where they stand. Write their best argument first.
- **Relationships before types.** Not "a grandma" but "the grandma who fails the exam on purpose for him". Useful pairs: grandparent and child, rivals who need each other, apprentice and a master who is wrong, siblings with one secret, stranger and the whole village, keeper and creature.
- **Change** is one thing they can now do and could not at the start. Show the same situation twice.
- Never reuse a name, a hair and colour combination, or a family set-up from the last four videos unless it is a planned series.

**Range.** Over any four videos use at least: one hero over 50 or under 8, one non-human lead or partner, one working adult who matters (shop, farm, ferry, workshop), two different body shapes, and heroes who are not all boys. Mix skin tones, hair types and ages in the crowd as a real place would.

**`hero_type`:** child · teenager · adult at work · grandparent · creature · robot · a pair

**Extras have jobs.** Each does one loop that belongs to the place and reacts 0.1 to 0.3 s after the others.

### Spec card: one per person, kept for the whole series
Write it into `videos/NAME/cards.json` before building. The next episode starts from the card, not from memory.
```
{"etta": {"age": "14", "wants": "...", "flaw": "...", "feeling_range": "impatient -> frightened -> ashamed",
  "body": {"height": 5.0, "scale": 1, "build": "narrow"}, "hair": "short, black", "clothes": "red cape, brown boots", "colour": "#c8372d (nobody else wears it)",
  "face": "round eyes, thin brows; resting face: smug", "moves": "always half a step ahead, taps her foot", "voice": "row etta in voices.json",
  "holds": "parcel, right hand", "never": "stands still while others talk", "still": "videos/NAME/cards/etta.jpg"}}
```
**Places** get one too: size in studs, furniture with coordinates, light preset, sound of the place, what is on the ground, which side is left, props with size.
Test before production: all people side by side in black: can you tell them apart? Each face in its three most important feelings, at phone size.

## 5. Character bank (own; check names before use)

| Name, role, age | Contradiction | Hands | Talks | Silhouette, colour, prop |
|---|---|---|---|---|
| Mabli, ferry pilot, 71 | fearless on water, scared of phone calls | taps the rail twice | gives the weather before answering | wide poncho, mustard, boat hook |
| Ozzie, apprentice baker, 12 | tidy worker, chaotic liar | wipes flour on his nose | "technically..." | apron like a tent, cream, wooden spoon |
| Hobb, dragon-back farmer, 55 | gentle with seedlings, hard with people | weighs soil in his palm | counts in threes | broad square, brown, seed tin |
| Sefa, fog keeper, 80 | strict about rules she plans to break | covers her mouth | avoids nouns outside | narrow cloak, grey with red lining, chalk |
| Dunstan, weather operator, 44 | loud boaster, secret crier | straightens his badge | "as planned" after each accident | round, teal overalls, giant wrench |
| Mop, cleaning robot | loves order, longs for snow | spins its brush | feelings as error codes | squat cylinder, pale yellow, mop |
| Captain Brine, mail-sub captain, 49 | quotes rules, forges signatures | clicks a stamp | everything is "cargo" | tall coat, navy, stamp |
| Pell, courier, 15 | nosy, very private | reads lips | "allegedly" | diving hood, orange, satchel |
| Grandma Ide, light farmer, 68 | generous with food, stingy with light | polishes a jar | speaks to people not born yet | bent A-shape, ochre shawl, lidded jar |
| Marn, volcano baker, 36 | honest bread, dishonest tongue | laughs before lying | "it's lovely!" | tall hat, soot white, bread shovel |
| Sable, egg broker, 29 | perfect manners, no patience | checks her gloves | calls everyone "friend" | long sharp coat, plum, egg case |
| Tova, dragon keeper, 17 | tender with beasts, prickly with helpers | ear to the ground | "I've got it." | harness X, moss green, rope |
| Brindle, baby dragon | tiny body, huge sense of rank | puffs one nostril | repeats the last word it heard | big head, stub wings, peach, eggshell hat |
| Kaelen, half-dragon tailor, 24 | bold clothes, hides own horns | tugs the hood | measures things aloud | hood and tail bulge, jade, tape |
| Old Gorse, dragon lullaby singer, 63 | huge, sings beautifully, ashamed of it | hides the songbook behind his back | calls dragons "sweetpea" | barrel, rust leather, tiny songbook |
| Bee, balloon-house child, 7 | wants to be useful, is the only thing light enough to fall upwards | holds on to furniture | asks "is that heavy?" | round, boots too big, tomato red, a brick on a string |
| Tam, moon farmer's child, 9 | grows darkness, sleeps with the lamp on | folds and unfolds a torch strap | counts out loud when afraid | short, wide helmet, white with violet, seed bag |
| Mrs Dobbin, corner shop, 47 | knows what everybody needs, never what she wants | straightens tins that are straight | answers before the question ends | square, olive apron, brass hand bell |
| Ansel, night-train passenger, 14 | acts bored, notices everything | spins a ticket | "whatever", then an exact detail | long and thin, charcoal, punched ticket |
| The Conductor | kind voice, merciless timetable | a watch with no hands | thoughts as station names | very tall, bottle green, lantern |
| Juno, dream patcher, 22 | fixes everyone, avoids sleep | twirls tape | "quick patch" | wide tool belt, lilac, glue gun |
| Gristle, retired nightmare | terrible shape, fussy manners | cracks knuckles politely | apologises after scaring | lumpy giant, black, tiny blue tie, teacup |
| Mr Quill, surveyor, 58 | precise, superstitious | licks his pencil | "roughly exactly" | stick, sand, tripod |
| Kettle, gardening robot | literal, hoards keepsakes | pats soil twice | repeats orders as questions | box with a spout arm, chipped white |
| Auntie Pru, cloud buyer, 60 | sells rain, hates getting wet | snaps her purse | prices everything, even hugs | dome, magenta, abacus |
| Fitz, cloud herder, 19 | brags about courage, never looks down | whistles off key | adds "famously" to untrue things | baggy trousers, sky blue, crook |
| Nerissa, merfolk lamp-mender, 33 | loves surface gadgets, distrusts surface people | flicks a fin | wrong names for tools | tapering tail, coral, net of bulbs |

More roles to mix in: postman, night nurse, clockmaker, lighthouse cook, school caretaker, bee-keeper, stall owner, gravedigger with a garden, retired knight, lost astronaut, twins who disagree, a very small queen.

## 6. Costume and silhouette
1. **Black test:** fill the cast in black. Can you still name each one? If not, change shape before colour: hat, hair mass, coat length, what they carry.
2. **One owner per colour.** The hero's colour appears on nobody else in the shot. In reference 2 the sister is the only yellow in a navy school, so she is found in any wide shot.
3. Three colours per person at most: main, second, one accent near the face.
4. **Clothes show the job and the wear:** patches, flour, salt lines, a badge on the wrong side. Rich and poor must read without a word.
5. Change the costume when the person changes (a sleeve torn, the coat given away).
6. Face: brows and eyes carry the acting. At least eight faces for the hero: neutral, curious, caught, trying not to laugh, worried, frightened, crying, decided. Keep the biggest one for one moment.
7. **When someone talks, only the mouth changes.** The brows and eyes keep the feeling. In reference 3 the whole face is swapped for each mouth shape and the feeling switches off while they speak.

## 7. Sets, props, light
- **3 to 6 sets per video**, at least two with really different light. Our last video used three, two of them bland. Return to a set only if something in it has changed.
- Every set: one thing in the foreground, the action in the middle, one living thing far away. A story detail on the wall that pays off or tells who lives here.
- **Prop rule:** a prop that matters appears three times: in use, in the background, in the payoff.
- Give each place its own light and keep it: direction, colour, brightness. Night blue with one warm lamp and low sun are safe; noon white burns out faces.
- Exposure: middle brightness 0.25 to 0.62, burnt-out area under 3.5 % in most shots. References 1 and 3 burn out whites in many shots (up to 40 % of the picture). Do not copy that.

## 8. Rights and sources
Checked 27 Dec 2026 on the official pages. This is a reading of the terms, not legal advice.

- **Roblox avatars, clothing and other Roblox-owned items** may not be used outside Roblox without their permission. Items made by users may be used only through Roblox's own features. So: **no catalogue mesh or texture in our own renders.** Look at the catalogue for ideas about shapes, then build our own version. [Terms of Use](https://en.help.roblox.com/hc/en-us/articles/115004647846-Roblox-Terms-of-Use)
- **Classic R6/R15 bodies, name and logo** are not allowed on commercial content without a licence. Our bodies are blocky, with our own proportions and our own faces. Never put the name in the channel brand. [Name and logo rules](https://en.help.roblox.com/hc/en-us/articles/115001708126-Roblox-Name-and-Logo-Guidelines)
- **Creator Store models** are for Roblox Studio only. [Terms](https://en.help.roblox.com/hc/en-us/articles/21308223046932-Creator-Store-Terms)
- If he wants to film real catalogue outfits inside Roblox Studio, that is a different production route with an open question: no page we found clearly allows or forbids story videos that earn money. Say so and let him decide.
- **No characters from games or memes** (Adopt Me, Doors, Blox Fruits, "brainrot" figures).
- **Free for paid videos, no credit needed:** Kenney, Quaternius, Poly Haven, ambientCG (all CC0). Sound: Sonniss GDC bundles, Freesound files marked CC0, YouTube Audio Library tracks with the standard licence. Library tracks marked Creative Commons **need credit** in the description.
- Never: Freesound "NC" files, licensed music from inside Roblox games, anything without a clear licence.
- Keep `sources.csv`: file, link, licence, date. No row, no use.

## 9. Costume ideas by role
Catalogue finds from 27 Dec 2026, seen only as search results. **Look, do not take** (section 8): model our own version. Many fan items copy games or films; avoid those.

| Role | Shape (ours) | Colour, prop | Where to look |
|---|---|---|---|
| Baker | round, tall floppy hat, apron | flour white, long peel | [Baker](https://www.roblox.com/catalog/120283563622376) |
| Mechanic | wide overalls, goggles up | rust orange, huge wrench | [Mechanic](https://www.roblox.com/catalog/139210364579832) |
| Post | peaked cap, satchel across | post red, blue letter | [hat](https://www.roblox.com/catalog/107010181583922) |
| Grandmother | stooped, shawl triangle | plum, knitting bag | [glasses](https://www.roblox.com/catalog/16563522391) |
| Grandfather | high trousers, cardigan | moss green, pocket watch | search "grandpa" |
| Child | big head, short legs, backpack | sky blue, paper kite | scale a body down |
| Farmer | brim hat, rolled sleeves | straw, seed tin | [hat](https://www.roblox.com/catalog/137043019701245) |
| Shopkeeper | sleeve garters, visor | olive, brass bell | search "shopkeeper" |
| Doctor, nurse, vet | knee-length coat | white and teal, head mirror | [outfit](https://www.roblox.com/catalog/17534030554) |
| Police | square shoulders, cap | navy, whistle | [bundle](https://www.roblox.com/bundles/349) |
| Diver | ball helmet, heavy boots | brass, air hose | [suit](https://www.roblox.com/catalog/16439576013) |
| Captain, ferry pilot | long coat, wide hat, poncho | sea navy or yellow, boat hook | [captain](https://www.roblox.com/bundles/32041072039819), "sou'wester" |
| Astronaut | puffed limbs, block on the back | white, one orange stripe, tether | [suit](https://www.roblox.com/catalog/17525220783) |
| Robot | limbs that do not match | tin grey, amber eye, wind-up key | [bundle](https://www.roblox.com/bundles/41139224829763) |
| Knight, wizard, queen | barrel chest / cone hat / wide train | dented silver / ink purple / deep red | "knight", "wizard robe", "royal gown" |
| Ghost | no legs, floating taper | pale cyan, old lantern | [bundle](https://www.roblox.com/bundles/252715725871775) |
| Merfolk | one tapering tail | teal, shell comb | [hair](https://www.roblox.com/catalog/15424802471) |
| Dragon rider, dragon keeper | padded vest and scarf / leather apron, long gloves | ember red, saddle strap / soot brown, bucket | [helmet](https://www.roblox.com/catalog/117707208164121) |
| Half-dragon, baby dragon | small horns, thick tail / big head, stub wings | jade, mitten over a claw / peach, eggshell cap | "dragon horns tail", [baby dragon](https://www.roblox.com/bundles/239163392815705) |
| Miner, lighthouse keeper | stocky, lamp on the helmet | charcoal, warm lamp | search "miner" |
