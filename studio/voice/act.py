#!/usr/bin/env python3
"""act.py - acted multi-voice voiceover for story Shorts (CPU only).

  python act.py --lines lines.json --cast cast.json --out out_dir [--takes 2] [--engine auto|chatterbox]

lines.json : [{"id","speaker","text","emotion","intensity","pause_before","pause_after", optional "say","seed","rate","takes"}]
             "say" = what the voice speaks if it must differ from "text" (captions always use "text").
cast.json  : {"speaker": {"engine":"qwen-design|qwen-preset|chatterbox|kokoro","design":"persona","voice":"aiden|am_puck",
              "anchor":"refs/x.wav","anchor_text":"...","lock":true,"pitch":0,"rate":1.0,"gain":0}}
Output     : lines/<id>.wav (48k mono), combined.wav, timings.json, report.json
Pipeline   : acted takes -> lock every take to the speaker's one anchor voice -> tidy gaps / pace / whisper / drive / breath
             -> ASR check -> best take -> emotion loudness offsets -> one global gain to -14 LUFS (dynamics kept).
"""
import argparse,difflib,gc,hashlib,json,os,re,shutil,subprocess,sys,tempfile,time,warnings
warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf, librosa
from scipy import signal
B=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,B); SR=48000
# inst: acting direction | db: loudness offset vs. narrator | wps: wanted words/sec | gap: longest pause kept (s)
# hp: high-pass Hz | drive: saturation | breath: add breath | tag: Chatterbox-Turbo tag | temp: sampling temperature
EMO={
"neutral":dict(inst="Speaks naturally and clearly at a lively pace.",db=0,wps=3.0,gap=.30,temp=.8),
"deadpan":dict(inst="Dry, deadpan and matter-of-fact, quick and close to the microphone, sharp comic timing, stressing one word.",db=-.5,wps=3.4,gap=.16,temp=.85),
"excited":dict(inst="Speaks very fast with explosive excitement and big swooping pitch, hooking the listener like an unbelievable secret.",db=1,wps=3.5,gap=.18,temp=.95),
"nervous":dict(inst="Panicking and lying: stammers, shaky trembling voice, nervous gulps and quick breaths, hesitates, then blurts the words out.",db=-2,wps=2.4,gap=.42,temp=.95,breath=.8,tag="[gasp]"),
"angry":dict(inst="Furious, shouting very loudly, harsh hard emphasis on every stressed word, exploding with rage.",db=4,wps=2.8,gap=.30,temp=.95,drive=.6),
"sad":dict(inst="Heartbroken, on the verge of tears, quivering voice that cracks, sniffling, slow and quiet.",db=-3.5,wps=2.1,gap=.60,temp=.95,tag="[sniff]"),
"shocked":dict(inst="Gasps in total shock, voice jumps up very high, yelling in disbelief and amazement.",db=3,wps=2.4,gap=.35,temp=1.0,tag="[gasp]",breath=.6),
"whisper":dict(inst="Whispers extremely quietly and breathily, terrified, almost no voice, slow and tense.",db=-7,wps=2.2,gap=.50,temp=.9,hp=180,whisper=1,breath=.7),
"warm":dict(inst="Chuckles softly, then speaks lovingly, tenderly and slowly with a smile in the voice.",db=-2.5,wps=2.0,gap=.55,temp=.9,tag="[chuckle]"),
"relieved":dict(inst="Lets out a big sigh of relief and laughs happily while speaking, voice bright and loose.",db=0,wps=2.6,gap=.45,temp=.95,tag="[laugh]"),
"laughing":dict(inst="Laughing out loud while speaking, giggling between words, delighted.",db=1,wps=2.6,gap=.45,temp=1.0,tag="[laugh]"),
"scared":dict(inst="Terrified, trembling, high tense voice, breathing fast.",db=-2,wps=2.6,gap=.40,temp=.95,breath=.7,tag="[gasp]"),
"sly":dict(inst="Sneaky and smug, low teasing drawl with a smirk.",db=-1,wps=2.6,gap=.35,temp=.9),
}
ALIAS={"happy":"excited","fast":"excited","hook":"excited","fear":"scared","surprised":"shocked","anger":"angry","chuckle":"warm","laugh":"laughing","relief":"relieved"}
def emo(n): n=(n or "neutral").lower(); return EMO[ALIAS.get(n,n) if ALIAS.get(n,n) in EMO else "neutral"]
def log(*a): print(time.strftime("%H:%M:%S"),*a,flush=True)
def words(t): return [w for w in t.split() if re.search(r"\w",w)]
def nrm(t): 
    t=re.sub(r"\s+"," ",re.sub(r"[^a-z0-9' ]"," ",re.sub(r"\[.*?\]"," ",t.lower().replace("’","'").replace("-"," ")))).strip()
    t=re.sub(r"([a-z])\1{2,}",r"\1",t); return " ".join({"29":"twenty nine","favourite":"favorite","okay":"ok","whooa":"whoa","woah":"whoa","mmm":"mm","mhm":"mm","yeah":"yeah","maxx":"max"}.get(w,w) for w in t.split())
def ab(p): return p if os.path.isabs(p) else os.path.join(B,p)

# ---------- DSP ----------
def ff(y,af):
    p=subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af",af,"-f","f32le","-ar",str(SR),"-"],input=y.astype(np.float32).tobytes(),capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode()[-300:])
    return np.frombuffer(p.stdout,np.float32).copy()
def env(y,h=480):
    r=librosa.feature.rms(y=y,frame_length=h*3,hop_length=h)[0]; return 20*np.log10(r+1e-7)
def active_db(y):
    e=env(y); e=e[e>e.max()-30]; return float(10*np.log10(np.mean(10**(e/10))))
def runs(m):
    d=np.diff(np.r_[0,m.astype(int),0]); return list(zip(np.where(d==1)[0],np.where(d==-1)[0]))
def tidy(y,gap,h=480):
    """trim ends, shorten pauses longer than `gap` seconds."""
    e=env(y,h); on=e>e.max()-42; idx=np.where(on)[0]
    if not len(idx): return y
    a,b=max(0,idx[0]-4)*h,min(len(e),idx[-1]+10)*h; y=y[a:b]; e=env(y,h); q=e<e.max()-40
    out=[];pos=0;f=int(.012*SR)
    for s,t in runs(q):
        n=(t-s)*h
        if n>gap*SR and s>0 and t<len(q):
            keep=int(gap*SR); c1=s*h+keep//2; c2=t*h-(keep-keep//2)
            seg=y[pos:c1].copy()
            if len(seg)>f: seg[-f:]*=np.linspace(1,0,f)
            out.append(seg); y[c2:c2+f]*=np.linspace(0,1,f); pos=c2
    out.append(y[pos:]); y=np.concatenate(out); k=int(.008*SR); y[:k]*=np.linspace(0,1,k); y[-k*4:]*=np.linspace(1,0,k*4); return y
def world(y,whisper=0.,semis=0.,formant=1.):
    import pyworld as pw
    fs=24000; x=librosa.resample(y,orig_sr=SR,target_sr=fs).astype(np.float64)
    f,t=pw.harvest(x,fs,f0_floor=70,f0_ceil=800); sp=pw.cheaptrick(x,f,t,fs); apr=pw.d4c(x,f,t,fs)
    if formant!=1:
        n=sp.shape[1]; ix=np.arange(n)/formant; sp=np.array([np.interp(ix,np.arange(n),r) for r in sp]).copy(order="C")
    if whisper>=.99:   # noise excitation only = real whisper phonation; flatten the voiced low-end tilt
        fr=np.fft.rfftfreq((sp.shape[1]-1)*2,1/fs); tilt=np.clip((fr/700.),.12,1.6)**1.3
        o=pw.synthesize(np.zeros_like(f),sp*tilt[None],np.ones_like(apr),fs)
    else: o=pw.synthesize(f*2**(semis/12),sp,np.clip(apr+whisper*(1-apr),0,1),fs)
    o=librosa.resample(o.astype(np.float32),orig_sr=fs,target_sr=SR)
    return o[:len(y)] if len(o)>=len(y) else np.pad(o,(0,len(y)-len(o)))
def breath(y,dur=.28,rng=None):
    """in-breath in the speaker's own vocal-tract colour: LPC of a loud vowel driven by noise."""
    rng=rng or np.random.default_rng(0); e=env(y); c=int(np.argmax(e))*480; s=y[max(0,c-2400):c+2400].astype(np.float64)
    a=librosa.lpc(librosa.resample(s,orig_sr=SR,target_sr=16000)+1e-6*rng.standard_normal(1600)[:len(librosa.resample(s,orig_sr=SR,target_sr=16000))],order=14)
    a=a*(.93**np.arange(len(a))); n=int(dur*16000); b=signal.lfilter([1],a,rng.standard_normal(n))
    b=signal.sosfilt(signal.butter(2,[500,5500],"band",fs=16000,output="sos"),b); t=np.linspace(0,1,n)
    b*=np.sin(np.pi*t**1.6)**1.5; b=librosa.resample(b.astype(np.float32),orig_sr=16000,target_sr=SR); return b/np.sqrt(np.mean(b**2)+1e-12)
def post(y,l,c,E,rng):
    I=float(l.get("intensity",.7)); y=tidy(y,l.get("gap",E["gap"]))
    n=len(words(l["text"])); want=l.get("wps",E["wps"]*c.get("rate",1.)*l.get("rate",1.)); cur=n/(len(y)/SR)
    r=float(np.clip(want/cur,.92,l.get("max_stretch",1.4))); p=float(c.get("pitch",0)); fx=[]
    if abs(r-1)>.03 or p: fx.append(f"rubberband=tempo={r:.3f}:pitch={2**(p/12):.4f}:formant=shifted:transients=crisp" if HAS_RB else f"atempo={r:.3f}")
    if fx: y=ff(y,",".join(fx))
    if l.get("whisper",E.get("whisper")) and I>=.4: y=world(y,whisper=1.)
    if E.get("hp"): y=signal.sosfilt(signal.butter(2,E["hp"],"high",fs=SR,output="sos"),y).astype(np.float32)
    else: y=signal.sosfilt(signal.butter(2,70,"high",fs=SR,output="sos"),y).astype(np.float32)
    y=y*10**((-20-active_db(y))/20)
    if E.get("drive"):
        k=1+2.2*E["drive"]*I; y=np.tanh(y*k*1.6)/(1.6*k)*1.08; y=ff(y,f"equalizer=f=2800:t=q:w=1.1:g={2.5*I:.1f}"); y=y*10**((-20-active_db(y))/20)
    if E.get("breath") and l.get("breath",True):
        lev=10**((-20-15+4*(E["breath"]*I-.5))/20); b=breath(y,.22+.14*I,rng)*lev; g=int(.05*SR); y=np.concatenate([b,np.zeros(g,np.float32),y])
        e=env(y); q=[(s,t) for s,t in runs(e<e.max()-38) if s*480>len(b)+SR*.3 and (t-s)*480>.26*SR and t<len(e)-5]
        if q and E is EMO["nervous"]:
            s,t=max(q,key=lambda x:x[1]-x[0]); m=breath(y[len(b):],min(.24,(t-s)*480/SR*.8),rng)*lev*.9; o=int((s+t)/2*480-len(m)/2); y[o:o+len(m)]+=m
    return (y*10**((l.get("db",E["db"]*(.4+.6*I/.8))+c.get("gain",0))/20)).astype(np.float32),r
def pitch(y):
    x=librosa.resample(y,orig_sr=SR,target_sr=16000); f,v,_=librosa.pyin(x,fmin=65,fmax=700,sr=16000,frame_length=1024,hop_length=256)
    e=librosa.feature.rms(y=x,frame_length=1024,hop_length=256)[0][:len(f)]; f=f[v&(e>e.max()*.02)]
    if len(f)<5: return 0.,0.,0.
    s=12*np.log2(f/55); return float(np.median(f)),float(s.std()),float(np.percentile(s,95)-np.percentile(s,5))

# ---------- ASR ----------
def asr(y):
    import speech; w=speech.words(y/(np.abs(y).max()+1e-6)*.7,SR); return " ".join(z[0] for z in w),w
def wer(ref,hyp):
    r,h=nrm(ref).split(),nrm(hyp).split(); d=np.arange(len(h)+1)
    for i,a in enumerate(r,1):
        p=d.copy(); d[0]=i
        for j,b in enumerate(h,1): d[j]=min(p[j]+1,d[j-1]+1,p[j-1]+(a!=b))
    return float(d[-1])/max(1,len(r))
def align(text,w,dur,on):
    """script words get ASR times; words ASR missed are interpolated by length between neighbours."""
    S=words(text); a=[nrm(x) for x in S]; b=[nrm(x[0]) for x in w]; T=[None]*len(S)
    for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if m[0]=="equal" or (m[0]=="replace" and m[2]-m[1]==m[4]-m[3]):
            for i,j in zip(range(m[1],m[2]),range(m[3],m[4])): T[i]=[w[j][1],w[j][2]]
    i=0
    while i<len(S):
        if T[i] is None:
            j=i
            while j<len(S) and T[j] is None: j+=1
            s=T[i-1][1] if i else on; e=T[j][0] if j<len(S) else dur
            if e-s<.05*(j-i): e=min(dur,s+.05*(j-i))
            L=np.cumsum([0]+[len(x)+1 for x in S[i:j]])/sum(len(x)+1 for x in S[i:j])
            for k in range(i,j): T[k]=[s+(e-s)*L[k-i],s+(e-s)*L[k-i+1]]
            i=j
        else: i+=1
    p=0; out=[]
    for x,(s,e) in zip(S,T): s=min(max(s,p),dur);e=min(max(e,s+.04),dur);p=s;out.append(dict(word=x,start=s,end=e))
    return out

# ---------- engines ----------
class QwenPool:
    """one model at a time; restarts itself if the OS kills it (low RAM)."""
    def __init__(s): s.q=None;s.m=None
    def gen(s,model,**k):
        from qwensrv import Qwen
        for n in range(4):
            try:
                if s.m!=model or s.q is None or s.q.p.poll() is not None: s.close(); log("loading",model); s.q=Qwen(model); s.m=model
                k.setdefault("max_new_tokens",int(12.5*(5+.9*len(k["text"].split())))); return s.q.gen(language="English",top_p=1.0,top_k=50,rep_penalty=1.05,**k)
            except Exception as e:
                log("  qwen retry:",str(e)[:120]); s.close(); time.sleep(8*(n+1))
        raise RuntimeError("Qwen failed 4 times (RAM?)")
    def close(s):
        if s.q: 
            try: s.q.close()
            except Exception: pass
        s.q=s.m=None
def ref10(p):
    """Chatterbox needs a >5 s reference: tile short clips to ~10 s."""
    y,_=librosa.load(p,sr=24000); y=y/np.abs(y).max()*.8
    while len(y)<6*24000: y=np.r_[y,np.zeros(6000,np.float32),y]
    o=os.path.join(CACHE,"r10_"+hashlib.md5((p+str(os.path.getmtime(p))).encode()).hexdigest()[:12]+".wav"); sf.write(o,y[:240000],24000); return o
class CB:
    def __init__(s):
        from cbturbo import CBTurbo; log("loading chatterbox-turbo (onnx)"); s.c=CBTurbo(enc="",dec="",emb="quantized",lm="q4")
    def lock(s,y24,anchor):
        """re-voice an acted take with the anchor's timbre (S3 speech tokens in, anchor speaker out). Acting stays."""
        _,ap,sp,ft=s.c.ref(ref10(anchor)); out=[]; n=int(9.6*24000)
        while len(y24):
            cut=len(y24)
            if cut>n: e=librosa.feature.rms(y=y24[n//2:n],frame_length=2400,hop_length=600)[0]; cut=n//2+int(np.argmin(e))*600
            seg=y24[:cut]; y24=y24[cut:]
            if len(seg)<4800: continue
            t=s.c.enc.run(None,{"audio_values":(seg/np.abs(seg).max()*.8)[None].astype(np.float32)})[1]
            st=np.concatenate([ap,t,np.full((1,3),4299,np.int64)],1); w=s.c.dec.run(None,dict(speech_tokens=st,speaker_embeddings=sp,speaker_features=ft))[0].squeeze()
            out.append(w[:len(seg)+1200])
        return np.concatenate(out)
    def say(s,text,style,anchor,seed,temp):
        """style ref drives the acting, anchor drives the timbre."""
        c=s.c; a=c.ref(ref10(anchor)); st=ref10(style); r=c.ref(st); k=st+"|"+anchor; c.cache[k]=[r[0],a[1],a[2],a[3]]
        return c.gen(text,k,seed=seed,temperature=temp)
    def sim(s,y,anchor):
        y=librosa.resample(y,orig_sr=SR,target_sr=24000); y=np.tile(y,int(np.ceil(6*24000/len(y))))[:240000]
        v=s.c.enc.run(None,{"audio_values":y[None].astype(np.float32)})[2].reshape(-1); return float(v/np.linalg.norm(v)@s.c.spk(ref10(anchor)))
ATEXT="Okay, listen to me for a second, because I have something to tell you. It happened right here, on this street, and I still can't believe it. Do you want to know what it was?"

def locked(cb,p,a,anchor):
    """the re-voiced take is kept next to the raw one: a restart after a crash costs seconds, not ten minutes"""
    f=p[:-4]+"_"+hashlib.md5((anchor+str(os.path.getsize(anchor))).encode()).hexdigest()[:8]+".lock.wav"
    if os.path.exists(f): return sf.read(f,dtype="float32")[0]
    y=cb.lock(a,anchor); sf.write(f,y,24000); return y
def main():
    global HAS_RB,CACHE
    ap=argparse.ArgumentParser(); ap.add_argument("--lines",help="JSON list, or an object with a \"lines\" list");ap.add_argument("--cast",required=True);ap.add_argument("--out",help="output folder")
    ap.add_argument("--studio",help="episode folder: reads script.json, writes voice/<id>.wav, voice/voice.wav, timings.json");ap.add_argument("--direction",help="JSON {line id:{inst,wps,gap,db,say,takes,seed,whisper,...}} overriding single lines")
    ap.add_argument("--only",help="comma list of ids to print/act first; others use cache")
    ap.add_argument("--takes",type=int,default=2);ap.add_argument("--engine",default="auto",help="chatterbox = low-RAM mode: no Qwen, uses refs/emo library")
    ap.add_argument("--lufs",type=float,default=-14);ap.add_argument("--save-refs",action="store_true",help="store best takes as emotion refs for --engine chatterbox")
    A=ap.parse_args(); T0=time.time()
    HAS_RB=" rubberband " in subprocess.run(["ffmpeg","-hide_banner","-filters"],capture_output=True,text=True).stdout
    if A.studio: A.lines=A.lines or os.path.join(A.studio,"script.json"); A.out=A.out or os.path.join(A.studio,"voice")
    L=json.load(open(A.lines,encoding="utf8")); L=L["lines"] if isinstance(L,dict) else L; ld=A.out if A.studio else os.path.join(A.out,"lines"); os.makedirs(ld,exist_ok=True)
    if A.direction:
        D=json.load(open(A.direction,encoding="utf8")); [l.update(D.get(l["id"],{})) for l in L]
    C=json.load(open(A.cast,encoding="utf8")); CACHE=os.path.join(B,"cache"); os.makedirs(CACHE,exist_ok=True);
    os.makedirs(os.path.join(B,"refs","emo"),exist_ok=True)
    for i,l in enumerate(L):
        l.setdefault("id",f"{i:03d}"); l.setdefault("speaker","narrator"); l.setdefault("text","")
        if l["speaker"] not in C: sys.exit(f"speaker '{l['speaker']}' missing in cast")
    Q=QwenPool(); jobs=[]; tm={}
    # 0. anchors
    for sp in sorted({l["speaker"] for l in L}):
        c=C[sp]; c.setdefault("engine","qwen-design"); c["_a"]=ab(c.get("anchor") or f"refs/{sp}_anchor.wav")
        if A.engine=="chatterbox" and c["engine"]!="kokoro": c["engine"]="chatterbox"
        if c["engine"] in("qwen-design","chatterbox") and not os.path.exists(c["_a"]):
            if A.engine=="chatterbox": sys.exit(f"no anchor for {sp}: {c['_a']}")
            log("designing anchor voice for",sp); a,sr=Q.gen("qwen3-vd",text=c.get("anchor_text",ATEXT),instruct=c["design"],voice_design="true",seed=c.get("seed",11),temperature=.8); sf.write(c["_a"],a,sr)
    # 1. acted takes (cached, grouped by model so each loads once)
    for i,l in enumerate(L):
        c=C[l["speaker"]];E=dict(emo(l.get("emotion")));E["temp"]=l.get("temp",E["temp"]); I=float(l.get("intensity",.7)); say=l.get("say",l["text"])
        for t in range(int(l.get("takes",A.takes))):
            seed=int(l.get("seed",101))+t*37; inst=l.get("inst",E["inst"])+(" Extremely intense, over the top." if I>=.85 and "inst" not in l else " Subtle, restrained." if I<.4 and "inst" not in l else "")
            if c["engine"]=="qwen-design": inst=c["design"]+" "+inst
            key=hashlib.md5(json.dumps([c["engine"],c.get("voice"),c["_a"] if c["engine"]=="chatterbox" else 0,inst,say,seed,E["temp"]]).encode()).hexdigest()[:16]
            jobs.append(dict(i=i,t=t,seed=seed,inst=inst,say=say,p=ab(c["file"]) if c["engine"]=="file" else os.path.join(CACHE,key+".wav"),e=c["engine"],E=E,l=l,c=c))
    t0=time.time();K=None
    for j in sorted([j for j in jobs if j["e"].startswith(("qwen","kokoro")) and not os.path.exists(j["p"])],key=lambda j:j["e"]):
        t1=time.time()
        if j["e"]=="kokoro":
            if K is None: from kokoro_onnx import Kokoro; K=Kokoro(ab("models/kokoro.onnx"),ab("models/voices.bin"))
            a,sr=K.create(j["say"],voice=j["c"].get("voice","am_puck"),speed=1.1,lang="en-us")
        elif j["e"]=="qwen-preset": a,sr=Q.gen("qwen3-cv",text=j["say"],instruct=j["inst"],speaker=j["c"].get("voice","aiden"),seed=j["seed"],temperature=j["E"]["temp"])
        else: a,sr=Q.gen("qwen3-vd",text=j["say"],instruct=j["inst"],voice_design="true",seed=j["seed"],temperature=j["E"]["temp"])
        sf.write(j["p"],a,sr); log(f"take {j['l']['id']} #{j['t']} {len(a)/sr:.1f}s audio in {time.time()-t1:.0f}s")
    Q.close();K=None; tm["acting"]=time.time()-t0
    # 2. voice lock / chatterbox
    t0=time.time(); cb=CB()
    for j in jobs:
        c,l=j["c"],j["l"]
        if j["e"]=="chatterbox" and not os.path.exists(j["p"]):
            en=ALIAS.get(l.get("emotion","neutral"),l.get("emotion","neutral")); st=ab(f"refs/emo/{l['speaker']}_{en}.wav"); st=st if os.path.exists(st) else c["_a"]
            tag=j["E"].get("tag"); a,sr=cb.say((tag+" " if tag and l.get("tag",True) and j["t"]%2==0 else "")+j["say"],st,c["_a"],j["seed"],.8); sf.write(j["p"],a,sr)
        a,sr=sf.read(j["p"],dtype="float32"); a=a if sr==24000 else librosa.resample(a,orig_sr=sr,target_sr=24000); j["raw"]=a
        if j["e"]=="qwen-design" and c.get("lock",True): a=locked(cb,j["p"],a,c["_a"])
        j["y"]=librosa.resample(a,orig_sr=24000,target_sr=SR)
    tm["lock"]=time.time()-t0
    # 3. post + check + pick
    t0=time.time(); rep=[]
    for i,l in enumerate(L):
        best=None
        for j in [j for j in jobs if j["i"]==i]:
            if j["e"]=="file": # a finished sound, not speech: keep it as it is
                y=j["y"]*10**(l.get("db",0)/20); d=len(y)/SR; best=((0,0),y,[(l["text"],.05,d-.05)],dict(take=0,wer=0,f0=0,f0_sd=0,dur=round(d,2),stretch=1.0,heard="(sound)"),j); continue
            y,r=post(j["y"].copy(),l,j["c"],j["E"],np.random.default_rng(j["seed"])); hyp,w=asr(y); f,sd,rg=pitch(y)
            q=dict(take=j["t"],wer=round(wer(l["text"],hyp),3),f0=round(f),f0_sd=round(sd,2),f0_range=round(rg,1),dur=round(len(y)/SR,2),stretch=round(r,2),heard=hyp)
            if j["e"]!="kokoro": q["same_voice"]=round(cb.sim(y,j["c"]["_a"]),2) if os.path.exists(j["c"]["_a"]) else None
            nd=l.get("wps",3)/(len(words(l["text"]))/(len(tidy(j["y"].copy(),l.get("gap",j["E"]["gap"])))/SR)); q["need"]=round(nd,2); k=(round(q["wer"]*5)/5,14*max(0,nd-1.3)-min(rg,20)-8*(q.get("same_voice") or 0)); rep.append(dict(id=l["id"],**q))
            if best is None or k<best[0]: best=(k,y,w,q,j)
        l["_y"],l["_w"],l["_q"]=best[1:4]
        if A.save_refs and best[4]["e"]=="qwen-design":
            en=ALIAS.get(l.get("emotion","neutral"),l.get("emotion","neutral")); sf.write(ab(f"refs/emo/{l['speaker']}_{en}.wav"),best[4]["raw"],24000)
        sf.write(os.path.join(ld,l["id"]+".wav"),l["_y"],SR,subtype="PCM_16"); log("picked",l["id"],json.dumps(best[3]))
    tm["check"]=time.time()-t0; del cb; gc.collect()
    # 4. assemble with real pauses, single global gain
    import pyloudnorm as pyln
    out=[];pos=0
    for l in L:
        pb=int(float(l.get("pause_before",0))*SR); out.append(np.zeros(pb,np.float32)); pos+=pb; l["_s"]=pos; out.append(l["_y"]); pos+=len(l["_y"]); pa=int(float(l.get("pause_after",.2))*SR); out.append(np.zeros(pa,np.float32)); pos+=pa
    mix=np.concatenate(out); g=10**((A.lufs-pyln.Meter(SR).integrated_loudness(mix))/20)
    def lim(y): # transparent look-ahead limiter at -1 dBFS
        y=y*g; p=np.abs(y); th=.84
        if p.max()<=th: return y
        from scipy.ndimage import maximum_filter1d,uniform_filter1d
        gr=np.minimum(1,th/(maximum_filter1d(p,481)+1e-9)); return (y*uniform_filter1d(gr,481)).astype(np.float32)
    mix=lim(mix); sf.write(os.path.join(A.out,"voice.wav" if A.studio else "combined.wav"),mix,SR,subtype="PCM_16"); TI=[]
    for l in L:
        y=mix[l["_s"]:l["_s"]+len(l["_y"])]; sf.write(os.path.join(ld,l["id"]+".wav"),y,SR,subtype="PCM_16"); s=l["_s"]/SR; e=env(y); on=int(np.argmax(e>e.max()-25))*480/SR
        TI.append(dict(id=l["id"],start=round(s,3),end=round(s+len(y)/SR,3),speaker=l["speaker"],text=l["text"],emotion=l.get("emotion"),rms_db=round(active_db(y),1),
            words=[dict(word=w["word"],start=round(s+w["start"],3),end=round(s+w["end"],3)) for w in align(l["text"],l["_w"],len(y)/SR,on)]))
    json.dump(TI,open(os.path.join(A.out,"timings.json"),"w",encoding="utf8"),indent=1,ensure_ascii=False)
    if A.studio:
        ST=dict(dur=round(len(mix)/SR,3),lines=[{k:x[k] for k in("id","speaker","text","start","end")} for x in TI],words=[dict(w=w["word"],start=w["start"],end=w["end"],line=x["id"]) for x in TI for w in x["words"]])
        p=os.path.join(A.studio,"timings.json"); json.dump(ST,open(p+".tmp","w",encoding="utf8"),indent=1,ensure_ascii=False); os.replace(p+".tmp",p)
    for x,l in zip(TI,L):
        q=l["_q"]; print(f"{x['id']:12s} {x['speaker']:9s} {x['end']-x['start']:5.2f}s {len(x['words'])/(x['end']-x['start']):4.1f}w/s F0 {q['f0']:4d}Hz sd {q['f0_sd']:4.1f}st {x['rms_db']:6.1f}dB x{q['stretch']:.2f} same {q.get('same_voice') or 0:.2f} WER {q['wer']:.2f} | {q['heard']}")
    tm["total"]=time.time()-T0; tm["audio_s"]=len(mix)/SR
    json.dump(dict(timing={k:round(v,1) for k,v in tm.items()},takes=rep),open(os.path.join(A.out,"report.json"),"w"),indent=1)
    log("done",{k:round(v,1) for k,v in tm.items()},"->",A.out)
if __name__=="__main__": main()
