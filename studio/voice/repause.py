#!/usr/bin/env python3
"""Put finished line recordings together again with the pauses of script.json, without the voice models (2 s instead of 12 min).
python3 repause.py ../episodes/<name>     reads voice/<id>.wav + timings.json, writes voice/voice.wav + timings.json"""
import json,os,sys,numpy as np,soundfile as sf
ep=sys.argv[1]; S=json.load(open(ep+'/script.json')); T=json.load(open(ep+'/timings.json')); old={l['id']:l for l in T['lines']}; W={}
for w in T['words']: W.setdefault(w['line'],[]).append(w)
out=[];pos=0;L=[];Wn=[];SR=None
for l in S['lines']:
    y,SR=sf.read(f"{ep}/voice/{l['id']}.wav",dtype='float32'); pb=int(l.get('pause_before',0)*SR); out.append(np.zeros(pb,'f')); pos+=pb; s=pos/SR; o=old[l['id']]
    out.append(y); pos+=len(y); L.append(dict(id=l['id'],speaker=l['speaker'],text=l['text'],start=round(s,3),end=round(s+len(y)/SR,3)))
    Wn+=[dict(w,start=round(w['start']-o['start']+s,3),end=round(w['end']-o['start']+s,3)) for w in W[l['id']]]; pa=int(l.get('pause_after',.2)*SR); out.append(np.zeros(pa,'f')); pos+=pa
m=np.concatenate(out); sf.write(ep+'/voice/voice.wav',m,SR,subtype='PCM_16'); T.update(dur=round(len(m)/SR,3),lines=L,words=Wn); T.pop('words_fixed',None); json.dump(T,open(ep+'/timings.json','w'),indent=1,ensure_ascii=False)
n=sum(len(l['text'].split()) for l in S['lines']); print(f"{len(m)/SR:.1f} s, {n/(len(m)/SR):.2f} words/s")
