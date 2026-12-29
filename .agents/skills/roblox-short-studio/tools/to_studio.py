#!/usr/bin/env python3
"""Turn our story.json into the files our render engine (studio/ of the repo) reads.
  python3 to_studio.py story.json STUDIO NAME --recording elevenlabs         every speaker an own voice (standard, references/elevenlabs.md)
  python3 to_studio.py story.json STUDIO NAME --recording "Adam - Dominant, Firm"      one voice for everybody (only if the owner wants it)
--recording = the voice comes from outside (ElevenLabs or a person): the cast is marked raw. Written for the recording: episodes/NAME/voices.json
(casting sheet: fill in voice and voice_id), dialogue-by-speaker.txt (one text per speaker) and dialogue-one-go.txt (the whole story).
A line may carry "tag" (the bracket text before it; without it the "emotion" words are used) and "hold": true (a wanted pause, never shortened).
Without --recording the free local models are prepared (timing tests only).
Writes STUDIO_COPY/episodes/NAME/script.json, voice/cast_NAME.json, voice/dir_NAME.json. Existing files are kept unless --force.
Every line gets its own speed, gap and acting text: the engine's own feelings ask for only 2.0-3.5 words/s, which made our last video slow.
Taken from each line: text, emotion, wps, pause, and if given do (verb and to whom), stress (one word), level (0-1), gap_after (seconds), sfx."""
import json, os, re, sys
# words in our free "emotion" text -> the engine's fixed list (it only sets loudness, breath and laugh tags; the acting text below says the rest)
MAP = [('whisper', 'whisper'), ('panic|out of breath|frighten|scared|afraid', 'scared'), ('shock|cold realisation', 'shocked'), ('cry|sad|loss|grief', 'sad'), ('angry|furious|shout', 'angry'), ('laugh|giggl', 'laughing'), ('excit|thrill', 'excited'), ('worried|guilty|nervous|caught|sheepish', 'nervous'),
       ('relie', 'relieved'), ('warm|fond|soft|tender|hopeful|understanding|cosy|proud', 'warm')]
def emotion(t): return next((e for k, e in MAP if re.search(k, t.lower())), 'deadpan' if re.search('dry|deadpan|matter|bored|calm|defiant', t.lower()) else 'neutral')
def speed(w): return 'Talks rapidly at a fast, natural chatting pace with no pauses.' if w >= 3.8 else 'Talks at a lively, natural pace, talking to a friend.' if w >= 3 else 'Takes time, leaves the words room, but never drags.' if w >= 2.2 else 'Says it slowly and simply, almost to nobody.'
def gap(l, nx, i):
    """silence after a line: written by hand, or from what happens next. Never the same length again and again"""
    if 'gap_after' in l: return l['gap_after']
    if nx is None or nx.get('pause'): return .04                                                               # the chosen pause of the next line does the work
    if nx['speaker'] != l['speaker']: return .05 if nx['speaker'] != 'narrator' else .10                       # answers come fast
    if nx.get('beat') != l.get('beat'): return .24
    if l.get('wps', 3.6) >= 4.4: return .04
    return (.08, .16, .12)[i % 3]
def main():
    a = [x for x in sys.argv[1:] if x != '--force']; force = '--force' in sys.argv; rec = None
    if '--recording' in a: i = a.index('--recording'); rec = a[i + 1]; del a[i:i + 2]
    if len(a) != 3: sys.exit(__doc__)
    s = json.load(open(a[0], encoding='utf8')); R, n = a[1], a[2]
    if not os.path.isdir(R + '/voice') or 'plugins/synced' in os.path.abspath(R): sys.exit(f'{R} must be the studio folder of the repo (or your own copy of it), not an installed plugin')
    cast = s.get('cast') or {}; sp = list(dict.fromkeys(l['speaker'] for l in s['lines'])); miss = [x for x in sp if x not in cast or not cast[x].get('voice')]
    if miss: sys.exit(f'story.json needs "cast" with a "voice" description for: {", ".join(miss)}')
    L = []; D = {}
    for i, l in enumerate(s['lines']):
        w = l.get('wps', 3.6); t = l.get('emotion', 'neutral'); nx = s['lines'][i + 1] if i + 1 < len(s['lines']) else None
        L.append(dict(id=l['id'], speaker=l['speaker'], text=l['text'], emotion=emotion(t), intensity=l.get('level', .55), pause_before=l.get('pause', 0), pause_after=round(gap(l, nx, i) + l.get('action_s', 0), 2), see=l.get('see', ''), beat=l.get('beat', ''), sfx=l.get('sfx', []), **({'hold': True} if l.get('hold') else {})))
        D[l['id']] = dict(wps=w, gap=.14 if w >= 3.8 else .2 if w >= 3 else .4, inst=f"{speed(w)} {t[0].upper() + t[1:]}." + (f" {l['do'][0].upper() + l['do'][1:]}." if l.get('do') else '') + (f" Stresses the word {l['stress']}." if l.get('stress') else ''), max_stretch=1.15 if l['speaker'] == 'narrator' else 1.1, takes=3)
    ch = [dict(id=k, name=v.get('name', k), age=v.get('age'), look=v.get('look', ''), voice=v['voice'], trait=v.get('trait', '')) for k, v in cast.items() if k != 'narrator']
    script = dict(title=s['title'], rule=s.get('rule', ''), hook=s['lines'][0]['text'], logline=s.get('premise', ''), characters=ch, places=s.get('places', []), lines=L)
    C = {k: dict(engine='qwen-design', design=cast[k]['voice'], anchor=f'refs/{n}_{cast[k].get("same_voice_as", k)}_anchor.wav') for k in sp}
    if rec: C = {k: dict(engine='file') if cast[k].get('sound') else dict(engine='recording', raw=True, voice=rec) for k in sp}   # "sound": true = a noise, not speech
    for p, x in ((f'{R}/episodes/{n}/script.json', script), (f'{R}/voice/cast_{n}.json', C), (f'{R}/voice/dir_{n}.json', D)):
        if os.path.exists(p) and not force: print('kept   ', p, '(use --force to replace)'); continue
        os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(x, open(p, 'w', encoding='utf8'), indent=1, ensure_ascii=False); print('written', p)
    print('gaps between lines (s):', ' '.join(f"{x['pause_after'] + (L[i + 1]['pause_before'] if i + 1 < len(L) else 0):.2f}" for i, x in enumerate(L)))
    if rec:
        W = lambda k: 'Narrator' if k == 'narrator' else cast[k].get('name', k); E = f'{R}/episodes/{n}'; vf = f'{E}/voices.json'; vs = json.load(open(vf, encoding='utf8')) if os.path.exists(vf) else {}; PT = 'quick, lively'      # pace tag of each voice; lines with "hold" are slow on purpose
        tg = lambda k: vs.get(k, {}).get('tags', f'[{PT}]').strip('[] '); tx = lambda l: f"[{', '.join(x for x in (l.get('tag') or l.get('emotion', 'neutral'), '' if l.get('hold') else tg(l['speaker'])) if x)}] {l['text']}"; out = []; own = rec.lower() == 'elevenlabs'; real = [k for k in sp if not cast[k].get('sound')]
        for l in s['lines']:
            if l['speaker'] not in real: continue
            if out and out[-1][0] == l['speaker']: out[-1][1].append(tx(l))
            else: out.append((l['speaker'], [tx(l)]))
        def put(f, t): p = f'{E}/{f}'; keep = os.path.exists(p) and not force; print('kept   ' if keep else 'written', p); keep or open(p, 'w', encoding='utf8').write(t)
        put('dialogue-one-go.txt', '\n\n'.join(f'{W(w)}: ' + '\n'.join(t) for w, t in out) + '\n')
        put('dialogue-by-speaker.txt', '\n\n'.join(f'##### {W(k)}  ({cast[k]["voice"]})\n' + '\n\n'.join(tx(l) for l in s['lines'] if l['speaker'] == k) for k in real) + '\n')
        put('voices.json', json.dumps({k: dict(voice='' if own else rec, voice_id='', model='eleven_v4', type=cast[k]['voice'], tags=f'[{tg(k)}]', say={}, plan='', date='') for k in real}, indent=1, ensure_ascii=False) + '\n')
        print(f'next: choose voices in voices.json, record (references/elevenlabs.md), then cd {R}/voice: cut_lines.py, pace.py, assemble.py'); return
    print(f'next: cd {R}/voice && venv/bin/python act.py --studio ../episodes/{n} --cast cast_{n}.json --direction dir_{n}.json --takes 3')
if __name__ == '__main__': main()
