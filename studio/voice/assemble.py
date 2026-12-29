#!/usr/bin/env python3
"""Put chosen recordings of every line together: loudness and tone per line, pauses of script.json, word times, voice.wav + timings.json (about 1 minute).
venv/bin/python assemble.py --ep ../episodes/NAME --cast cast_X.json --direction dir_X.json --picks picks_X.json
picks: {"L01": {"src": "cache/x.wav", "tempo": 1.1}, "L25": {"src": "...", "cut": [0.5, 1.1]}, "L07": {"keep": true}}
  src = a take in the final voice, still raw (tone, trimming and loudness are done here) | keep = the line wav that act.py made (saved once in voice/pre/)
  tempo = speed-up without pitch change (limit: tempo_max in config/approved.json) | cut = use only this part of the take, seconds | gap_max, pause_after_max = ceilings from pace.py: they shorten pauses and never make one longer | other keys (gap, db, whisper ...) override the direction file"""
import argparse,json,os,shutil,numpy as np,soundfile as sf,librosa,act
P=argparse.ArgumentParser(); [P.add_argument('--'+k,required=True) for k in('ep','cast','direction','picks')]; A=P.parse_args(); SR=act.SR; act.HAS_RB=True
L=json.load(open(A.ep+'/script.json'))['lines']; D=json.load(open(A.direction)); C=json.load(open(A.cast)); K=json.load(open(A.picks)); V=A.ep+'/voice'; os.makedirs(V+'/pre',exist_ok=True); out=[];pos=0;TL=[];TW=[];R=[]
for l in L:
    k=K.get(l['id'],{'keep':True}); m=dict(l); m.update(D.get(l['id'],{})); m.update({q:v for q,v in k.items() if q not in('src','keep','tempo','cut','pause_after_max','gap_max')}); c=C[l['speaker']]; E=dict(act.emo(l.get('emotion'))); E['breath']=0; gap=min(m.get('gap',E['gap']),k.get('gap_max',9))
    if k.get('src'):
        y,sr=sf.read(act.ab(k['src']),dtype='float32'); y=y[int(k['cut'][0]*sr):int(k['cut'][1]*sr)] if 'cut' in k else y; y=librosa.resample(y,orig_sr=sr,target_sr=SR); y=act.tidy(y,gap); n=len(act.words(l['text'])); m['wps']=n/(len(y)/SR)*k.get('tempo',1.); m['max_stretch']=9; 
        if c.get('raw'):      # an outside recording with its own acting: no effects, only a low cut, a little speed and the level of the picks file
            t=k.get('tempo',1.); y=act.ff(y,f'highpass=f=60'+(f',rubberband=tempo={t}:formant=preserved:transients=crisp' if abs(t-1)>.01 else '')); y=y*10**((-20+m.get('db',0)-act.active_db(y))/20)
        else: y,_=act.post(y,m,c,E,np.random.default_rng(1))
    else:
        p=f"{V}/pre/{l['id']}.wav"
        if not os.path.exists(p): shutil.copy(f"{V}/{l['id']}.wav",p)
        y=sf.read(p,dtype='float32')[0]; t=k.get('tempo',1.); y=act.ff(y,f'rubberband=tempo={t}:formant=shifted:transients=crisp') if t!=1 else y
        if 'gap' in k or 'gap_max' in k: y=act.tidy(y,gap)
        I=float(m.get('intensity',.7)); y=y*10**((-20+m.get('db',E['db']*(.4+.6*I/.8))+c.get('gain',0)-act.active_db(y))/20) if c['engine']!='file' else y*10**((-27-act.active_db(y))/20)      # same loudness rule as fresh takes
    out.append(np.zeros(int(min(l.get('pause_before',0),k.get('pause_after_max',9))*SR),'f')); pos+=len(out[-1]); hyp,w=act.asr(y) if c['engine']!='file' else ('(sound)',[(l['text'],.05,len(y)/SR-.05)]); e=act.env(y); on=int(np.argmax(e>e.max()-25))*480/SR; s=pos/SR
    TL.append(dict(id=l['id'],speaker=l['speaker'],text=l['text'],start=round(s,3),end=round(s+len(y)/SR,3))); TW+=[dict(w=q['word'],start=round(s+q['start'],3),end=round(s+q['end'],3),line=l['id']) for q in act.align(l['text'],w,len(y)/SR,on)]
    f0,sd,rg=act.pitch(y); n=len(act.words(l['text'])); R.append(f"{l['id']} {l['speaker'][:5]:5s} {len(y)/SR:5.2f}s {n/(len(y)/SR):4.1f}w/s F0 {f0:3.0f} sd {sd:3.1f} range {rg:4.1f} level {act.active_db(y):6.1f} WER {act.wer(l['text'],hyp):.2f} | {hyp}"); out.append(y); pos+=len(y); out.append(np.zeros(int(min(l.get('pause_after',.2),k.get('pause_after_max',9))*SR),'f')); pos+=len(out[-1])
import pyloudnorm as pyln
from scipy.ndimage import maximum_filter1d,uniform_filter1d
m=np.concatenate(out); m=m*10**((-14-pyln.Meter(SR).integrated_loudness(m))/20); p=np.abs(m); m=(m*uniform_filter1d(np.minimum(1,.84/(maximum_filter1d(p,481)+1e-9)),481)).astype('f'); sf.write(V+'/voice.wav',m,SR,subtype='PCM_16')
for q in TL: sf.write(f"{V}/{q['id']}.wav",m[int(q['start']*SR):int(q['end']*SR)],SR,subtype='PCM_16')
json.dump(dict(dur=round(len(m)/SR,3),lines=TL,words=TW),open(A.ep+'/timings.json','w'),indent=1,ensure_ascii=False); print('\n'.join(R)); d=len(m)/SR; print(f"TOTAL {d:.1f} s, {sum(len(act.words(l['text'])) for l in L)/d:.2f} words/s")
