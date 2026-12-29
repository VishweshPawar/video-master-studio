#!/usr/bin/env python3
"""voice-pack.html: everything somebody needs to record the voices of this film elsewhere (texts to copy, directions, lengths, pictures, characters). python3 build_voice_pack.py"""
import json,html,os
H=os.path.dirname(os.path.abspath(__file__)); T={l['id']:l for l in json.load(open(H+'/../../studio/episodes/nine/timings.json'))['lines']}; e=html.escape
# id: (block, text for ElevenLabs, how in plain words, what we see)
L={
'L01':('E1','[matter-of-fact, quick] We have nine mountains. Every night, Mrs. Crumb counts TEN.','As if it were normal. Lean on the last word.','A mountain with legs and a bell walks past an old woman.'),
'L02':('C','[counting, bored] Eight. Nine. [very pleased] TEN! [calling out] Shut the gate, Biscuit.','Bored, bored, then very pleased. Then calls a dog.','She draws chalk strokes. The tenth is a small one.'),
'L03':('E1',"[offended, quick] I'm not Biscuit, I'm ETTA. Biscuit was her dog.",'Insulted, for the hundredth time.','Etta, arms crossed. Mrs. Crumb hands her a bone.'),
'L04':('E1','[low warning voice] When the sun goes, the wind comes. [cheerful] Our barn still sends postcards.','First half a warning, second half a happy joke.','Sun, storm, then a postcard of a barn on holiday.'),
'L05':('C','[teasing, affectionate] Always on my left, eh? [chuckles] Showing me your pretty side.','Teases a big shy animal she loves.','The mountain walks beside her and turns its face away.'),
'L06':('E1','[groaning, impatient] That walk takes her TWO hours.','Groans.','Etta runs a circle around the slow old woman.'),
'L07':('E1',"[showing off, fast] I'm the fastest runner in three valleys. [proud] NOBODY ever has to wait for me.",'Shows off. This sentence comes back to hurt her.','She sprints and hands a letter to a surprised man.'),
'L08':('E1',"[excited, conspiring] If I beat her time, she'd have to learn my name.",'A brilliant idea, a little shy on "my name".','She grabs the shepherd’s crook.'),
'L09':('E3','[shouting, bossy, thrilled] Run, you lazy lumps!','Shouted over the shoulder while running.','Etta drives nine running mountains.'),
'L10':('E3','[shouting in triumph] Eleven minutes!','Yelled, out of breath, laughing.','She holds up her stopwatch.'),
'L11':('E1',"[annoyed] But Number One wouldn't go in.",'Annoyed, flat at the end.','The biggest mountain stops and looks back.'),
'L12':('E3','[straining, shouting] I counted NINE! MOVE!','Pushing something far too heavy.','She pushes its foot with both hands.'),
'L13':('E1','[smug] So he moved, and I shut the gate.','Smug. Case closed.','It steps away, she falls flat, then bolts the gate.'),
'L14':('E1',"[whispers, amused] The fence only reaches their ankles, but we don't mention it.",'Gossip behind a hand.','Nine giants behind a tiny fence.'),
'L15':('E2','[proud, then slowly worried] I waited for Mrs. Crumb to say well done... until the sun was gone.','Starts proud, ends small.','Etta waits on a crate. Day, sunset, night.'),
'L16':('E2','[quiet, frightened] One lamp, far out. Hers. [very quiet] Not moving.','Cold shock. Three short drops.','Far away in the storm: one lamp.'),
'L17':('E2','[panicking, breathless] I ran, and the wind threw me back. I ran FASTER, and it took my stopwatch.','Fast, gasping.','The wind throws her over and tears off her watch.'),
'L18':('E3','[screaming, desperate] Mrs. Crumb! Come IN!','Screamed as far as she can.','She clings to a pole.'),
'L19':('E2','[hushed, amazed] Then something stepped over the fence... and the wind stopped.','Almost no voice. Wonder.','A giant foot. Then total silence.'),
'L20':('E2','[soft, realising] They always walk between her and the wind. [ashamed] That was never their pretty side.','She understands, and is ashamed that she laughed.','The mountain’s other side: solid ice.'),
'L21':('E2',"[calm, holding back] But you can't run behind a mountain. You take a step... and you wait.",'Holds herself back.','One giant step, one small step.'),
'L22':('E2','[soft, listening] And in the quiet, I could hear her counting.','Listens into the dark.','Mrs. Crumb, covered in snow, with a lamp and a red cape.'),
'L23':('C','[hoarse, freezing, stubborn] Eight, nine... no. Once more. One, two...','Tired and cold, refuses to give up.','She counts the mountains again.'),
'L24':('E2',"[gentle, close to tears] She wasn't lost. She was WAITING.",'Very small and warm. The heart of the film.','Etta’s face. The torn cape in the old hand.'),
'L25':('E3','[tiny, shy voice] Ten.','One word, like answering the register at school.','Etta raises her hand.'),
'L26':('C','[hiding great relief] There you are, Etta. [dry, tender] You took your time.','She says the right name for the first time.','The cape goes back on Etta’s shoulders.'),
'L27':('E2','[happy, trying to hide it] Two hours home. [grinning] My worst time ever.','Happy, pretends not to be.','They walk home slowly, arm in arm.'),
'L28':('C',"[playful, sure of herself] Shut the gate, Biscuit. [pitying, with a smile] Poor things, they'd be lost without me.",'A wink in the voice.','Behind her a mountain steps over the fence.'),
'L29':('X','Shhh.','A very deep, soft breath.','The mountain asks Etta to keep the secret.'),
'L30':('E2','[warm, sharing a secret] So we never told her who looks after who. [proud] All TEN of us.','A secret between friends, then proud.','All of them. Then Mrs. Crumb looks at us. She knows.')}
B=[('E1','etta-1','Etta tells the story: the funny start','Fast and dry, like a friend telling you something.'),('E2','etta-2','Etta tells the story: storm and ending','Quieter and closer. Let it breathe.'),('E3','etta-3','Etta in the scene: shouting, and one tiny word','Same voice as above. Four shouts, then “Ten.” very small.'),('C','crumb','Mrs. Crumb','Dry, warm, never in a hurry.')]
def m(s): return f"{int(s//60)}:{s%60:04.1f}"
def btn(i): return f'<button data-c="{i}">Copy</button>'
P=[('Etta','A young adult woman who sounds very youthful. Bright, slightly husky voice, neutral accent. Quick, dry and witty, a little breathless, speaking fast like a friend sharing a story. Close to the microphone, studio-quality recording.','15, runs parcels, times everything with her stopwatch. Red headband, red cape, black braid.','Wants Mrs. Crumb to say “well done, Etta”. Always first, never waits, and learns that somebody was waiting for her.'),
('Mrs. Crumb','A woman of eighty with a low, warm, raspy voice and a light country accent. Dry humour, speaking at a relaxed, natural pace, never shouting, a smile she tries to hide. Close to the microphone, studio-quality recording.','81, shepherd of nine mountains. Green coat, grey bun, crook twice her height.','Seems muddled: counts ten, calls Etta by her dog’s name. She was right all the time.')]
o=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Nine Mountains voice pack</title><style>
:root{--bg:#f4f6fb;--card:#fff;--ink:#17203a;--mut:#5a6482;--line:#d9dfee;--red:#c8322b;--blue:#2f4b9c}@media(prefers-color-scheme:dark){:root{--bg:#0f1426;--card:#182039;--ink:#e9edf9;--mut:#a3aeca;--line:#2b3658;--red:#ff7a6e;--blue:#9db4ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}main{max-width:820px;margin:auto;padding:28px 16px 60px}h1{font-size:28px;line-height:1.2;margin:0 0 6px}h2{font-size:20px;margin:36px 0 10px}h3{font-size:17px;margin:0}p{margin:8px 0}.mut{color:var(--mut)}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:12px 0}.top{display:flex;gap:12px;align-items:flex-start;justify-content:space-between}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.6 ui-monospace,Consolas,monospace;margin:12px 0 0;padding:12px;background:var(--bg);border-radius:8px}
button{font:600 14px system-ui;padding:10px 14px;border:0;border-radius:8px;background:var(--blue);color:var(--card);cursor:pointer;flex:none}ol,ul{padding-left:22px;margin:8px 0}li{margin:4px 0}.row{display:grid;grid-template-columns:86px 1fr;gap:12px;padding:12px 0;border-top:1px solid var(--line)}.row b{color:var(--red)}.t{font-variant-numeric:tabular-nums;font-size:14px;color:var(--mut)}.w{font-weight:600}.s{font-size:14px;color:var(--mut)}</style><main>
<h1>Nine Mountains, and She Counts Ten</h1><p class="mut">Voice pack for ElevenLabs · 87 seconds · 2 voices · 29 lines</p>
<h2>The story</h2><p>On a white plain, nine mountains walk home every evening like sheep. Their old shepherd, Mrs. Crumb, always counts ten. Etta, her young helper, thinks she counts wrong and cannot even remember her name.</p><p>One day Etta brings the herd home in eleven minutes instead of two hours, to impress her. But Mrs. Crumb does not come in. She stands out in the deadly wind with a lamp, counting again and again, because one is missing. Number ten was always Etta.</p>
<h2>The two voices</h2>''']
n=0; J={}
for nm,pr,look,who in P:
    n+=1; J[f'p{n}']=pr; o.append(f'<div class="card"><div class="top"><h3>{e(nm)}</h3>{btn(f"p{n}")}</div><p>{e(look)} {e(who)}</p><p class="s">Voice Design prompt:</p><pre id="p{n}">{e(pr)}</pre></div>')
o.append('<p class="mut">Pick an adult voice that sounds young for Etta. ElevenLabs does not accept recordings of anyone under 18 for making a voice. Use one voice for all three Etta texts.</p><h2>How to record</h2><ol><li>Choose the model <b>Eleven v4</b>. The words in [brackets] are acting directions, it does not read them out.</li><li>Paste one text, generate, listen. Not good? Generate again, every try sounds different.</li><li>If a single line is weak, generate only that line and send it as an extra file, for example <b>L16.mp3</b>.</li><li>Voice only: no music, no effects, no echo. MP3 or WAV.</li><li>Keep the words exactly as written, because captions and mouths use them.</li></ol><p>You do not have to hit the times below. I cut the files into lines and move pictures, captions, mouths, music and effects to your voice.</p><h2>The four texts</h2>')
for k,f,t,d in B:
    tx='\n\n'.join(v[1] for i,v in L.items() if v[0]==k); s=sum(T[i]['end']-T[i]['start'] for i,v in L.items() if v[0]==k); J[k]=tx
    o.append(f'<div class="card"><div class="top"><div><h3>{e(t)}</h3><p class="mut" style="margin:4px 0 0">{e(d)} Save as <b>{f}.mp3</b>. About {s:.0f} seconds of speech.</p></div>{btn(k)}</div><pre id="{k}">{e(tx)}</pre></div>')
o.append('<h2>Full transcript with times</h2><p class="mut">Times come from the present draft. “How long” is a good target.</p>')
N={'narrator':'Etta (telling)','etta':'Etta (in scene)','crumb':'Mrs. Crumb','one':'Number One'}
for i,v in L.items():
    q=T[i]; o.append(f'<div class="row"><div class="t"><b>{i}</b><br>{m(q["start"])}<br>{q["end"]-q["start"]:.1f} s long</div><div><div class="s">{N[q["speaker"]]}</div><div class="w">{e(q["text"])}</div><div>{e(v[2])}</div><div class="s">Picture: {e(v[3])}</div></div></div>')
o.append('<p class="mut">L29 “Shhh” is optional, I already have a sound for it.</p><h2>Send me</h2><ul><li>etta-1, etta-2, etta-3 and crumb, as MP3 or WAV. One long file works too.</li><li>For a monetised channel you need a paid ElevenLabs plan. The free plan has no commercial licence.</li></ul></main><script>document.querySelectorAll("button").forEach(b=>b.onclick=async()=>{const e=document.getElementById(b.dataset.c),t=e.textContent;let ok=false;try{await navigator.clipboard.writeText(t);ok=true}catch(_){const r=document.createRange();r.selectNodeContents(e);const s=getSelection();s.removeAllRanges();s.addRange(r);try{ok=document.execCommand("copy")}catch(_){}}b.textContent=ok?"Copied":"Marked, press Ctrl+C";setTimeout(()=>b.textContent="Copy",1800)})</script></html>')
open(H+'/voice-pack.html','w').write('\n'.join(o))
# the words must be exactly the words of the script
import re
W=lambda s: re.sub(r"[^a-z' ]",' ',re.sub(r'\[.*?\]',' ',s).lower().replace('’',"'")).split()
bad=[i for i in T if W(L[i][1])!=W(T[i]['text'])]; print('lines',len(L),'word mismatch',bad); print({k:len(v) for k,v in J.items()})
