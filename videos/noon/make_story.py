"""python3 videos/noon/make_story.py -> story.json. The words are the owner's own script (script.txt), word for word: do not edit them here."""
import json, os, re
D = os.path.dirname(os.path.abspath(__file__)); L = []
def l(sp, beat, emo, text, see, new=None, wps=3.8, **k):
    q = dict(id=f'L{len(L)+1:02d}', speaker=sp, beat=beat, emotion=emo, text=text, see=see, wps=wps, **k)
    if new: q['new'] = new
    L.append(q)
N, K, G, DB, MI, VI = 'narrator', 'king', 'mina', 'dobb', 'miller', 'folk'
l(N, 'hook', 'matter of fact', "In this valley, you're as strong as your shadow is long.", 'From above: the village square is a sundial. An old lady with an endless shadow throws a house.', 'strong as your shadow', 4.1)
l(N, 'hook', 'proud', 'At sunset, you can throw a house.', 'The house flies past the low sun. The neighbour throws it back.', 'neighbours throw a house', 4.0)
l(N, 'hook', 'dry', "At noon, you can't lift a spoon.", 'The same lady at noon, no shadow at all, bent over a spoon that does not move.', 'a spoon too heavy to lift', 3.9)
l(N, 'world', 'matter of fact, warning', "And once the sun is gone, you can't even lift your blanket, so you'd better be in bed already.", 'Everybody races home, their shadows in front of them. The sun goes, the shadows snap off, everybody drops where he stands. Dobb lies one step from his bed.', 'everybody drops at once', 4.4)
l(N, 'world', 'telling a secret', 'Beat the king in a duel, and you get his crown.', 'A crown on a head so high that it does not fit in the picture.', 'a crown to win', 4.0)
l(N, 'world', 'dry', 'But the king picks the time. He always picks sunset.', 'The king flicks the pointer of a sundial to the last mark.', 'the king chooses the hour', 3.9)
l(N, 'world', 'awed', "He's nine feet tall, and he fights on top of a hill. His shadow touches the sea.", 'His shadow runs over the hill, over the village and into the water.', 'a shadow that reaches the sea', 4.0)
l(N, 'complication', 'flat', 'Last summer, he got thirsty. So he picked up our river, and he took it home.', 'He rolls the river up like a carpet and walks off with it under his arm. A fish looks out of the end.', 'a river rolled up like a carpet', 4.1)
l(K, 'complication', 'smug', '"Want it back?"', 'He looks down over the roll.', 'the king mocks them', 3.4)
l(N, 'complication', 'flat', 'he said.', 'The village in the dry river bed.', None, 4.2)
l(K, 'complication', 'smug', '"Come and win it."', 'His shadow covers all of them.', 'the challenge', 3.5)
l(N, 'complication', 'dry', 'My brother tried. He lasted four seconds.', 'The brother poses, the king flicks one finger.', 'one flick of a finger', 4.0)
l(N, 'complication', 'dry', 'He landed in another country. He sends postcards.', 'Postcards land on a table, each from farther away.', 'postcards from far away', 3.8)
l(N, 'want', 'brave', "So it was my turn. And I'm the smallest girl in the valley.", 'A line of villagers takes one step back. One small girl does not.', 'the smallest girl in the line', 4.0)
l(N, 'hero', 'dry', 'At sunset, my neighbors throw houses. I throw a chair.', 'Shadow play on a wall: houses fly, then a very small shadow throws a chair.', 'one chair among the houses', 3.9)
l(VI, 'complication', 'bossy', '"Then train harder at sunset,"', 'Neighbours with houses on one hand talk down to her.', 'advice from everybody', 4.0)
l(N, 'complication', 'dry', 'they said.', 'She looks at her own short shadow.', None, 4.2)
l(N, 'choice', 'thinking, then sure', "But at sunset, everybody's strong. So I trained at noon.", 'She looks up. The sun climbs, her shadow shrinks into her shoes.', 'she trains without a shadow', 3.7)
l(N, 'training', 'effort', 'Day one. I tried to lift a spoon.', 'One table, one spoon, no shadow. She pulls with both hands and both feet.', 'day one, one spoon', 3.7)
l(N, 'training', 'dry', 'My best friend Dobb ate my soup while he waited.', 'Dobb next to her, eating her soup.', 'Dobb eats her soup', 4.1)
l(N, 'training', 'hushed', 'Day forty. The spoon moved.', 'The same picture. The spoon turns a finger wide.', 'the spoon moves', 3.3)
l(N, 'training', 'amused', 'Dobb screamed.', 'Dobb screams, soup everywhere.', 'Dobb screams', 3.0)
l(N, 'training', 'deeply happy', 'Day one hundred. I ate the soup. It was cold. It was the best soup of my life.', 'She lifts the spoon to her mouth, and cries a little.', 'the first spoon of soup', 3.5)
l(N, 'training', 'rising', "Year one, a chair. Year two, a cow. Year three, I picked up Dobb's whole house, with Dobb in it.", 'The same picture again and again: chair, cow, house.', 'a cow, then a house', 4.0)
l(DB, 'training', 'excited', '"Is it sunset?"', 'Dobb looks out of the window of the flying house.', 'Dobb in the window', 3.6)
l(N, 'training', 'dry', 'he yelled.', 'The whole house in the air.', None, 4.2)
l(G, 'training', 'calm', '"No,"', 'Her face under the house, quite relaxed.', None, 3.0)
l(N, 'training', 'calm', 'I said.', 'Her shoes: no shadow.', None, 4.0)
l(G, 'training', 'calm, dry', '"It\'s lunch."', 'She sets the house down on her other hand.', 'it is only lunch', 3.0)
l(N, 'crisis', 'determined', "So I climbed the king's hill. He looked down. Then he looked further down.", 'The king searches the horizon, then his chin, then his shoes.', 'he cannot find her', 3.9)
l(K, 'crisis', 'smug', '"Sunset,"', 'He points at the low sun.', None, 3.0)
l(N, 'crisis', 'flat', 'he said.', 'She shrugs.', None, 4.2)
l(G, 'crisis', 'flat', '"Fine,"', 'She steps on the first mark.', None, 3.0)
l(N, 'crisis', 'flat', 'I said.', 'Both on the giant clock.', None, 4.2)
l(N, 'crisis', 'tense', 'Nobody had ever lasted one minute against him. And the sun takes ten minutes to go down.', 'Ten marks on the hill. His shadow is the hand of the clock.', 'ten minutes to survive', 4.1)
l(N, 'duel', 'dry', 'Minute one. He threw a forest at me. I climbed out of a tree.', 'Trees rain from the sky. Her head comes out of a treetop.', 'a forest from the sky', 3.9)
l(N, 'duel', 'dry', 'Minute three. He threw a windmill. The miller was still in it.', 'A windmill stands on its roof. The miller sits in the door.', 'a windmill with the miller', 3.9)
l(MI, 'duel', 'polite', '"Evening,"', 'The miller, upside down, lifts his cap.', 'a polite miller', 3.0)
l(N, 'duel', 'dry', 'said the miller.', 'She nods back.', None, 4.2)
l(N, 'duel', 'awed', 'Minute five. His shadow was still growing, and so was he.', 'He grows out of the picture.', 'he grows', 3.8)
l(N, 'duel', 'fast', 'He swung our river at me like a whip. I ducked. It flew over three hills, and it landed right back where it belonged.', 'The river cracks through the air, over the hills and down into its bed.', 'the river flies home', 4.2)
l(G, 'duel', 'polite', '"Thank you,"', 'She waves at him.', 'she thanks him', 3.2)
l(N, 'duel', 'dry', 'I said.', 'The village dances in the water.', None, 4.2)
l(N, 'duel', 'dry', 'He did not like that.', 'His face goes red.', 'he is furious', 3.4)
l(N, 'duel', 'exhausted', 'Minute nine. I could hardly stand. And the king picked up his own castle, and he held it over his head.', 'His shadow is one mark from the end. The castle leaves the ground.', 'a castle over his head', 3.7)
l(K, 'duel', 'triumphant', '"Any last words?"', 'The king under his castle.', 'last words', 3.3)
l(N, 'duel', 'flat', 'he said.', 'She, tiny, below.', None, 4.2)
l(G, 'reversal', 'calm', '"Just a question,"', 'She looks past him at the sun.', None, 3.3)
l(N, 'reversal', 'calm', 'I said.', 'The last slice of sun.', None, 4.2)
l(G, 'reversal', 'calm', '"What time is it?"', 'He looks over his shoulder.', 'she asks for the time', 3.2, hold=True)
l(N, 'reversal', 'quiet', 'And the sun went down.', 'The light goes out. All the shadows go in one blink.', 'the light goes out', 3.0, hold=True, action_s=.4)
l(N, 'reversal', 'quiet, dry', "No sun. No shadow. And you really don't want to be holding a castle when that happens.", 'The king with the castle, in blue dark, no shadow.', 'the wrong moment for a castle', 3.7)
l(N, 'reversal', 'tense', 'His arms shook. His knees shook.', 'His arms, his knees.', 'the king shakes', 3.3)
l(N, 'reversal', 'cold realisation', "And right underneath it stood Dobb, with a bowl of soup. He'd come to cheer.", 'Dobb with a bowl and a small flag under the castle.', 'Dobb stands underneath', 3.8)
l(N, 'payoff', 'whisper', 'The castle fell.', 'It falls. Black.', 'the castle falls', 2.7, hold=True, action_s=.35)
l(N, 'payoff', 'whisper', 'And then it stopped.', 'One hand span above the soup.', 'it stops', 2.7, hold=True, action_s=.3)
l(N, 'payoff', 'quiet', 'The king opened one eye. I was holding it up. In the dark.', 'He looks. The smallest girl holds up the castle.', 'she holds it in the dark', 3.2, hold=True)
l(K, 'payoff', 'whisper, shaken', '"But there\'s no sun,"', 'He whispers.', None, 3.2)
l(N, 'payoff', 'quiet', 'he whispered.', 'The stars above them.', None, 4.0)
l(G, 'payoff', 'warm', '"I know,"', 'She smiles.', None, 2.8)
l(N, 'payoff', 'warm', 'I said.', 'Dobb looks up.', None, 4.0)
l(G, 'payoff', 'warm, proud', '"I trained at noon."', 'Her face under the castle.', 'the reason', 2.8, hold=True, action_s=.4)
l(N, 'button', 'amused', "He tried to hand me his crown. He couldn't lift it. So I helped.", 'The crown lies on the ground, the king pulls with both hands. She picks it up with one finger.', 'the crown is too heavy', 3.7)
l(N, 'button', 'light', 'The next day, at lunch, somebody was lying outside my door. It was the king.', 'Noon. The door opens on two huge feet.', 'the king on the doorstep', 3.9)
l(K, 'button', 'humble', '"Teach me,"', 'He lies flat, without a shadow.', 'he wants to learn', 2.8)
l(N, 'button', 'soft', 'he said.', 'She thinks.', None, 4.0)
l(N, 'button', 'warm', 'So I gave him a spoon.', 'The same table, the same spoon, now with the king.', 'the spoon again', 3.2)
l(N, 'button', 'dry', 'Dobb ate his soup.', "Dobb eats the king's soup.", "Dobb eats the king's soup", 3.2)
l(N, 'button', 'proud, into the camera', "Everybody's strong at sunset. Come and find me at noon.", 'From above: the sundial at noon. She stands in the middle without a shadow, a house on one hand.', 'she calls the viewer', 3.3)
norm = lambda t: re.sub(r'\s+', ' ', t).strip(); src = norm(open(f'{D}/script.txt', encoding='utf8').read()); assert norm(' '.join(q['text'] for q in L)) == src, 'the lines are not the script'
F = lambda s: next(q['id'] for q in L if s in q['text'])
v = 'ElevenLabs, his own recording'
for q in L: q['wps'] = round(q['wps'] * .9, 2)                 # calmer than my first guess: the whole video about 160 s
S = dict(title='I Trained at Noon', premise='In a valley where your strength is as long as your shadow, the smallest girl trains at noon, when nobody has any, to beat a king who only fights at sunset.', target_s=163, tone='absurd',
  rule="You're as strong as your shadow is long.", world='a green valley with a sundial for a village square, a king on a hill and the sea at the end', world_type='fantasy kingdom',
  why_only_here='The duel has a clock: his shadow. When the sun is gone, the strongest man of the valley is the weakest, and only somebody who trained without a shadow can hold his castle.',
  hero=dict(name='Mina, 10 (she is never named)', want='the river back for the village', flaw='none: she is right from the start and nobody believes her', fear='that she is too small to matter', can_lose='Dobb, her best friend, under the castle'),
  twist='Without sun nobody has strength, except the one who never used it.', new_meaning='Before: training at noon is silly, she cannot even lift a spoon. After: at noon she learned to be strong without a shadow, so the dark cannot take it away.',
  hook_type='rule of the town', shape='the trick', twist_type='the weak thing was holding it all', ending_type='places swapped', hero_type='child',
  questions=[dict(q='Who can beat the king?', opens=F('Beat the king'), closes=F('He tried to hand me')), dict(q='Will the river come back?', opens=F('Last summer'), closes=F('He swung our river')), dict(q='Why train at noon?', opens=F('So I trained at noon'), closes=F('"I trained at noon."')), dict(q='What will the lying king do?', opens=F('The next day'), closes=F('Everybody')), dict(q='What is it like in this valley?', opens='L01', closes=F('Everybody'))],
  plants=[dict(what='without sun you cannot lift a blanket', line=F('And once the sun'), payoff=F('And the sun went down')), dict(what='she trains at noon', line=F('So I trained at noon'), payoff=F('"I trained at noon."')), dict(what='Dobb and the soup', line=F('My best friend'), payoff=F('And right underneath')), dict(what='the spoon', line=F('I tried to lift'), payoff=F('So I gave him a spoon')), dict(what='the shadow is the clock', line=F('Nobody had ever'), payoff=F('And the sun went down'))],
  weaknesses=['Very short spoken answers with "he said" in between: the face of the speaker must be on screen for his words.', 'Longer than our last videos: the training and the duel need a new picture every 1.5 s.', 'Rule must be understood without words in second 1: the long shadow must be the biggest thing in the picture.'],
  cast={N: dict(name='Mina telling it', age=10, voice=v, same_voice_as=G), G: dict(name='Mina', age=10, look='Smallest of all, dark hair in a high knot like the pointer of a sundial, red band, sun-yellow dungarees, white shirt', voice=v, trait='polite when she wins'),
    K: dict(name='The king', age=50, look='Nine feet tall, big rust-red beard, crimson coat with white fur, gold crown', voice=v, trait='always picks sunset'), DB: dict(name='Dobb', age=10, look='Round, ginger curls, freckles, green striped sweater, always a bowl of soup', voice=v, trait='always hungry, always there'),
    MI: dict(name='The miller', age=60, look='White cap, white apron, grey moustache', voice=v, trait='polite in every position'), VI: dict(name='A neighbour', age=45, look='Farmer with a house on one hand', voice=v, trait='knows everything better')},
  places=[dict(id='valley', desc='village square = sundial, houses round it, river bed, windmill, the king\'s hill with the castle at -z, the sea at +z', light='noonsun')], lines=L)
json.dump(S, open(f'{D}/story.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False); print(len(L), 'lines, words match the script')
