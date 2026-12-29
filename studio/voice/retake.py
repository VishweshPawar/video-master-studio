"""Retake single lines at EXACTLY the old length: python retake.py <episode> ID:"direction" ... ; replaces lines in voice/<id>.wav and voice.wav, timings stay."""
import sys,json,os,types,numpy as np,soundfile as sf
import act; from act import *
ep=sys.argv[1]; cast=json.load(open(sys.argv[2])); act.HAS_RB=True; act.CACHE=os.path.join(B,'cache')
S={l['id']:l for l in json.load(open(ep+'/script.json'))['lines']}; T={l['id']:l for l in json.load(open(ep+'/timings.json'))['lines']}
mix,_=sf.read(ep+'/voice/voice.wav',dtype='float32'); Q=QwenPool(); raw={}
for a in sys.argv[3:]:
    i,inst=a.split(':',1); l=S[i]; c=cast[l['speaker']]
    for t in range(4):
        p=f"{act.CACHE}/re_{i}_{abs(hash(inst))%99999}_{t}.wav"
        y,sr=Q.gen('qwen3-vd',text=l['text'],instruct=c['design']+' '+inst,voice_design='true',seed=900+t*53,temperature=.95); sf.write(p,y,sr); raw.setdefault(i,[]).append(p); log(i,t,round(len(y)/sr,2))
Q.close(); cb=CB()
for i,ps in raw.items():
    l=S[i];c=cast[l['speaker']]; old,_=sf.read(f'{ep}/voice/{i}.wav',dtype='float32'); lev=active_db(old); best=None
    for p in ps:
        y,sr=sf.read(p,dtype='float32'); y=cb.lock(y,ab(c['anchor'])); y=librosa.resample(y,orig_sr=24000,target_sr=SR); y=tidy(y,.16); r=len(y)/len(old)
        y=ff(y,f"rubberband=tempo={r:.4f}:formant=shifted:transients=crisp"); y=y[:len(old)] if len(y)>=len(old) else np.pad(y,(0,len(old)-len(y))); y=y*10**((lev-active_db(y))/20)
        h,w=asr(y); f,sd,rg=pitch(y); e=wer(l['text'],h); log(i,'tempo',round(r,2),'spread',round(sd,2),'range',round(rg,1),'wer',round(e,2),h)
        k=(round(e*4)/4+(1 if r>1.42 or r<.8 else 0),-sd)
        if best is None or k<best[0]: best=(k,y,sd,r)
    f0,sd0,_=pitch(old); log(i,'OLD spread',round(sd0,2),'NEW',round(best[2],2))
    if best[0][0]<.3 and best[2]>sd0+.3:
        y=np.clip(best[1],-.89,.89); s=int(round(T[i]['start']*SR)); mix[s:s+len(y)]=y[:len(mix)-s]; sf.write(f'{ep}/voice/{i}.wav',y,SR,subtype='PCM_16'); log(i,'REPLACED')
sf.write(ep+'/voice/voice.wav',mix,SR,subtype='PCM_16')
