#!/usr/bin/env python3
"""Cut recordings from outside (ElevenLabs, a person) into the lines of a script and pick the best take of every line.
venv/bin/python cut_lines.py --ep ../episodes/NAME --out takes_NAME --picks picks_NAME.json --files a.mp3 b.wav ...
One file may hold the whole story or a single line. Several files = several takes. Words that are not in the script (a spoken name, a direction read aloud)
are left out and reported. Afterwards: assemble.py with the new picks file."""
import argparse,json,os,re,subprocess,difflib,numpy as np,soundfile as sf,act
P=argparse.ArgumentParser(); P.add_argument('--ep',required=True); P.add_argument('--out',required=True); P.add_argument('--picks',required=True); P.add_argument('--files',nargs='+',required=True)
P.add_argument('--max_tempo',type=float,default=json.load(open(os.environ.get('YT_CONFIG') or os.path.dirname(os.path.abspath(__file__))+'/../../config/approved.json'))['voice']['tempo_max']); P.add_argument('--keep',nargs='*',default=[],help='lines that keep their old recording'); P.add_argument('--cuts',help='json {line:[start,end]} in seconds of the recording: exact places, so a finished episode is always cut the same way'); A=P.parse_args(); CUT=json.load(open(A.cuts)) if A.cuts else {}
SR=act.SR; L=json.load(open(A.ep+'/script.json'))['lines']; os.makedirs(A.out,exist_ok=True)
NUM=dict(zip('0 1 2 3 4 5 6 7 8 9 10 11 12'.split(),'zero one two three four five six seven eight nine ten eleven twelve'.split())); NUM.update({'missus':'mrs','misses':'mrs','10s':'ten'})
def norm(w): w=re.sub(r"[^a-z0-9']",'',w.lower().replace('’',"'")).strip("'"); return NUM.get(w,w)
ref=[(norm(w),l['id']) for l in L if l['id'] not in A.keep for t in act.words(re.sub(r'\[.*?\]',' ',l['text'])) for w in re.split(r'[-…]|\.\.\.',t) if norm(w)]
def like(a,b): return 1. if a==b else (.55 if len(a)>3 and difflib.SequenceMatcher(None,a,b).ratio()>.65 else 0)
def match(h):
    """best path through script words x heard words; words in a row count more, so one single line finds its place"""
    n,m=len(ref),len(h); S=np.full((n+1,m+1,2),-1e9); S[:,0,0]=0; S[0,:,0]=-.3*np.arange(m+1); B=np.zeros((n+1,m+1,2),int)
    for i in range(1,n+1):
        for j in range(1,m+1):
            k=like(ref[i-1][0],h[j-1]); d=[S[i-1,j-1,0]+(2*k if k else -.6),S[i-1,j-1,1]+(2*k+.5 if k else -.4)]; q=int(np.argmax(d)); S[i,j,1]=d[q]; B[i,j,1]=q
            g=[S[i-1,j,0]-.02,S[i-1,j,1]-.02,S[i,j-1,0]-.3,S[i,j-1,1]-.3]; q=int(np.argmax(g)); S[i,j,0]=g[q]; B[i,j,0]=q
    i,j=n,m; s=int(np.argmax(S[i,j])); out={}
    while i>0 and j>0:
        b=B[i,j,s]
        if s==1: out[i-1]=j-1; i-=1; j-=1; s=b
        else: i,j,s=(i-1,j,b) if b<2 else (i,j-1,b-2)
    return {i:j for i,j in out.items() if like(ref[i][0],h[j])}
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).copy()
def quiet(e,a,b,late):
    """quietest place between a and b seconds; the middle of a silence, else the lowest point"""
    a,b=int(a*100),max(int(a*100)+1,int(b*100)); w=e[max(0,a):b]
    if not len(w): return a/100
    lo=np.where(w<=max(w.min()+3,-62))[0]; return (max(0,a)+int(np.median(lo)))/100
import speech; T={}
for fi,f in enumerate(A.files):
    y=load(f); H=[(norm(p),a,b,w) for w,a,b in speech.words(y,SR) for p in re.split(r'[-…]|\.\.\.',w) if norm(p)]; M=match([h[0] for h in H]); used=set(M.values()); h=SR//100
    e=20*np.log10(np.sqrt(np.convolve(np.pad(y,(0,h))**2,np.ones(2*h)/(2*h),'same')[::h])+1e-7); e-=np.percentile(e,95)
    span={}
    for i,j in M.items(): span.setdefault(ref[i][1],[]).append(j)
    inside=set()
    for l in L:
        ids=[i for i,r in enumerate(ref) if r[1]==l['id']]; js=span.get(l['id'],[])
        if not ids or len(js)<max(1,.6*len(ids)): continue
        a,b=min(js),max(js); hit=[i for i in ids if i in M]      # first or last script words misheard: take the unknown words next to them along
        for _ in range(hit[0]-ids[0]):
            if a and a-1 not in used and H[a][1]-H[a-1][2]<.5: a-=1
        for _ in range(ids[-1]-hit[-1]):
            if b+1<len(H) and b+1 not in used and H[b+1][1]-H[b][2]<.5: b+=1
        inside|=set(range(a,b+1)); pe=H[a-1][2] if a else 0.; nx=H[b+1][1] if b+1<len(H) else len(y)/SR
        t0=quiet(e,max(0,min(pe,H[a][1])-.10),H[a][1]+.06,True) if a else max(0,H[a][1]-.4); t1=quiet(e,H[b][2]-.06,max(H[b][2],nx)+.10,False) if b+1<len(H) else min(len(y)/SR,H[b][2]+.9)
        t0,t1=CUT.get(l['id'],(t0,t1)) if len(A.files)==1 else (t0,t1); c=y[int(t0*SR):int(t1*SR)]; t=act.tidy(c,9.); hyp=' '.join(H[j][0] for j in range(a,b+1)); r=' '.join(ref[i][0] for i in ids); f0,sd,rg=act.pitch(t)
        n=f"{A.out}/{l['id']}_x{fi+1}.wav"; sf.write(n,c,SR,subtype='PCM_16')
        T.setdefault(l['id'],[]).append(dict(src=n,wer=act.wer(r,hyp),dur=len(t)/SR,wps=len(ids)/(len(t)/SR),f0=f0,sd=sd,range=rg,at=[round(float(t0),2),round(float(t1),2)],heard=hyp))
    extra=[H[j] for j in range(len(H)) if j not in inside and j not in used]
    print(f"{os.path.basename(f)}: {len(y)/SR:.1f} s, {len(H)} words heard, {len(span)} lines found"+(f"; NOT in the script: "+', '.join(f"{w[3]} ({w[1]:.1f}s)" for w in extra) if extra else ''))
old=json.load(open(A.picks)) if os.path.exists(A.picks) else {}; K={}; med={}; O={q['id']:q['end']-q['start'] for q in json.load(open(A.ep+'/timings.json'))['lines']} if os.path.exists(A.ep+'/timings.json') else {}
for l in L:
    if l['id'] in T: med.setdefault(l['speaker'],[]).append(T[l['id']][0]['f0'])
for l in L:
    q=T.get(l['id'])
    if not q:
        if l['id'] in A.keep: K[l['id']]=old.get(l['id'],{'keep':True}); print(l['id'],'keeps its old recording')
        else: print(l['id'],'MISSING:',l['text'])
        continue
    q.sort(key=lambda t:(round(t['wer'],2)>.12,-t['sd']-t['range']*.2+t['wer']*8)); b=q[0]; tempo=min(A.max_tempo,max(1.,b['dur']/O.get(l['id'],1e9)))      # slower than the pace the pictures were built for: a little faster, never stretched
    K[l['id']]={'src':b['src'],'whisper':False,**({'tempo':round(tempo,2)} if tempo>1.02 else {})}; m=float(np.median(med[l['speaker']])); flag=' CHECK WORDS' if b['wer']>.12 else ''; flag+=' CHECK SPEAKER' if b['f0'] and abs(12*np.log2(b['f0']/m))>9 else ''
    print(f"{l['id']} {l['speaker'][:5]:5s} file {b['src'].rsplit('_x',1)[1][:-4]}, {len(q)} take(s)  {b['dur']:5.2f}s {b['wps']:4.1f}w/s x{tempo:.2f}  F0 {b['f0']:3.0f} sd {b['sd']:3.1f} range {b['range']:4.1f}  WER {b['wer']:.2f}  at {b['at']}{flag}{'  heard: '+b['heard'] if b['wer']>0 else ''}")
json.dump(K,open(A.picks,'w'),indent=1); json.dump(T,open(A.out+'/lines.json','w'),indent=1); print('picks ->',A.picks)
