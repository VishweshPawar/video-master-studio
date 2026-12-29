"""Nine Mountains, ElevenLabs voice Adam: take the doubled "Nine" out of L02 and write picks_adam.json (speed, longest pause, level per line)."""
import json,numpy as np,soundfile as sf,act
SR=act.SR; T=json.load(open('takes_adam/lines.json')); y,_=sf.read('takes_adam/L02_x1.wav',dtype='float32'); y=act.tidy(y,9.); e=act.env(y); q=[(a*480,b*480) for a,b in act.runs(e<e.max()-40) if (b-a)*480>.25*SR and a>0 and b<len(e)]
print('L02 pauses',[(round(a/SR,2),round(b/SR,2)) for a,b in q]); assert len(q)==4
m=lambda k:(q[k][0]+q[k][1])//2                       # Eight | Nine | Nine | Ten | Shut the gate, Biscuit
sf.write('takes_adam/L02_fix.wav',np.r_[y[:m(1)],y[m(2):]],SR,subtype='PCM_16')
FAST={'L01':1.10,'L02':1.08,'L03':1.08,'L04':1.10,'L05':1.10,'L06':1.08,'L07':1.10,'L08':1.04,'L09':1.05,'L10':1.04,'L11':1.06,'L12':1.06,'L13':1.06,'L14':1.05,'L15':1.05,'L17':1.05,'L19':1.05,'L20':1.06,'L21':1.05,'L27':1.08,'L28':1.10,'L30':1.05}
GAP={'L02':.26,'L15':.36,'L16':.45,'L19':.34,'L20':.42,'L21':.42,'L23':.42,'L24':.40,'L26':.40,'L30':.40,'L28':.26}
P={}; lv={k:act.active_db(sf.read(v[0]['src'],dtype='float32')[0]) for k,v in T.items()}; med=-17.5
for k in sorted(T): P[k]={'src':'takes_adam/L02_fix.wav' if k=='L02' else T[k][0]['src'],'tempo':FAST.get(k,1.),'gap':GAP.get(k,.28),'db':round(float(np.clip(.6*(lv[k]-med),-4.5,3.2)),1),'whisper':False}
P['L26']['db']=1.0; P['L29']={'keep':True}; json.dump(P,open('picks_adam.json','w'),indent=1)
