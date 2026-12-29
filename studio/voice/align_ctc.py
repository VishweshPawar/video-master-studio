#!/usr/bin/env python3
"""Exact word times by forced alignment (wav2vec2, letters against sound), line by line. Checks timings.json, --write corrects the starts that are clearly wrong.
Letters show up about 60 ms after the sound begins, so the median difference is taken as zero.
venv/bin/python align_ctc.py --ep ../episodes/NAME [--write]"""
import argparse,json,re,numpy as np,soundfile as sf,librosa,os,onnxruntime as ort
P=argparse.ArgumentParser(); P.add_argument('--ep',required=True); P.add_argument('--write',action='store_true'); P.add_argument('--skip',nargs='*',default=[]); A=P.parse_args()
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/w2v')      # vocab.json and onnx/model.onnx of huggingface.co/Xenova/wav2vec2-base-960h (Apache 2.0)
M=ort.InferenceSession(B+'/model.onnx',providers=['CPUExecutionProvider']); V=json.load(open(B+'/vocab.json')); T=json.load(open(A.ep+'/timings.json'))
def viterbi(lp,tk):
    """best path: blank,letter,blank,letter...; first and last frame of every letter and its probability"""
    bl=V['<pad>']; S=[bl]
    for t in tk: S+=[t,bl]
    n,m=lp.shape[0],len(S); D=np.full((n,m),-1e9); K=np.zeros((n,m),int); D[0,0]=lp[0,bl]; D[0,1]=lp[0,S[1]]
    for f in range(1,n):
        for j in range(m):
            c=[D[f-1,j],D[f-1,j-1] if j else -1e9,D[f-1,j-2] if j>1 and S[j]!=bl and S[j]!=S[j-2] else -1e9]; k=int(np.argmax(c)); D[f,j]=c[k]+lp[f,S[j]]; K[f,j]=k
    j=m-1 if D[-1,m-1]>D[-1,m-2] else m-2; out=[[] for _ in tk]
    for f in range(n-1,-1,-1):
        if j%2: out[j//2].append(f)
        j-=K[f,j]
    return [(min(q),max(q)+1,float(np.exp(np.mean([lp[f,t] for f in q])))) for q,t in zip(out,tk)]
y,sr=sf.read(A.ep+'/voice/voice.wav',dtype='float32'); y=librosa.resample(y,orig_sr=sr,target_sr=16000); SAY={'mrs':'MISSUS'}; D=[]
for l in T['lines']:
    W=[w for w in T['words'] if w['line']==l['id']]
    if l['id'] in A.skip or l['speaker']=='one': continue
    a=max(0,l['start']-.05); x=y[int(a*16000):int((l['end']+.05)*16000)]; x=(x-x.mean())/(x.std()+1e-6)
    lo=M.run(None,{M.get_inputs()[0].name:x[None].astype(np.float32)})[0][0]; lp=lo-np.logaddexp.reduce(lo,axis=1,keepdims=True)
    tk=[];own=[]
    for i,w in enumerate(W):
        q=re.sub(r"[^a-z']",'',w['w'].lower().replace('’',"'")); q=SAY.get(q,q.upper())
        if i: tk.append(V['|']); own.append(-1)
        for c in q: tk.append(V[c]); own.append(i)
    sp=viterbi(lp,tk); f=len(x)/16000/lp.shape[0]
    for i,w in enumerate(W):
        s=[k for k,o in zip(sp,own) if o==i]; t0=a+s[0][0]*f; t1=a+s[-1][1]*f+.03; D.append((w['start']-t0,w['w'],l['id'],w['start'],t0,float(np.mean([k[2] for k in s])))); w['_']=(t0,t1)
    for i,w in enumerate(W): w['_']=w['_'][0],D[len(D)-len(W)+i][5]
d=np.array([q[0] for q in D]); print(f"{len(D)} words, old minus exact: median {np.median(d)*1000:.0f} ms, over 80 ms off: {(abs(d)>.08).sum()}, sure of the letters: {np.mean([q[5] for q in D]):.2f}")
for q in D:
    if abs(q[0])>.12 or q[5]<.3: print(f"  {q[2]} {q[1]:10s} old {q[3]:.2f} exact {q[4]:.2f}  {q[0]*1000:+.0f} ms  score {q[5]:.2f}")
m=float(np.median(d))
for k,w in enumerate(T['words']):
    t=w.pop('_',None)
    if t and t[1]>.5 and abs(w['start']-t[0]-m)>.08:
        n=round(t[0]+m,3); print('  corrected',w['line'],w['w'],w['start'],'->',n); w['start']=n; w['end']=max(w['end'],round(n+.08,3)); q=T['words'][k-1]
        if k and q['line']==w['line']: q['end']=min(q['end'],n)
if A.write: json.dump(T,open(A.ep+'/timings.json','w'),indent=1,ensure_ascii=False); print('written')
