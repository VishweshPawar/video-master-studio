"""Minimal Chatterbox-Turbo ONNX runtime wrapper (CPU, sampling)."""
import os, numpy as np, librosa, onnxruntime as ort
from tokenizers import Tokenizer
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"models","cbturbo")
class CBTurbo:
    def __init__(s,lm="q4",dec="quantized",enc="quantized",emb="quantized",threads=2):
        so=ort.SessionOptions(); so.intra_op_num_threads=threads; so.log_severity_level=3
        f=lambda n,d: ort.InferenceSession(f"{D}/onnx/{n}{'_'+d if d else ''}.onnx",so,providers=["CPUExecutionProvider"])
        s.enc=f("speech_encoder",enc); s.emb=f("embed_tokens",emb); s.lm=f("language_model",lm); s.dec=f("conditional_decoder",dec)
        s.tok=Tokenizer.from_file(f"{D}/tokenizer.json"); s.cache={}
        s.kv=[(i.name,np.float16 if "float16" in i.type else np.float32) for i in s.lm.get_inputs() if "past_key" in i.name]
    def ref(s,p):
        if p not in s.cache:
            a,_=librosa.load(p,sr=24000); s.cache[p]=s.enc.run(None,{"audio_values":a[None].astype(np.float32)})
        return s.cache[p]
    def spk(s,p):
        v=s.ref(p)[2].reshape(-1); return v/np.linalg.norm(v)
    def gen(s,text,ref,temperature=0.8,top_p=0.95,top_k=1000,rep=1.2,seed=0,max_new=500):
        rng=np.random.default_rng(seed); cond,ptok,spk,feat=s.ref(ref)
        ids=np.array([s.tok.encode(text).ids],np.int64); e=s.emb.run(None,{"input_ids":ids})[0]
        e=np.concatenate([cond,e],1); n=e.shape[1]; past={k:np.zeros((1,16,0,64),t) for k,t in s.kv}; g=[6561]
        for i in range(max_new):
            o=s.lm.run(None,dict(inputs_embeds=e,attention_mask=np.ones((1,n),np.int64),
                position_ids=(np.arange(n)[None] if i==0 else np.array([[n-1]])).astype(np.int64),**past))
            l=o[0][0,-1].astype(np.float64); u=np.unique(g); l[u]=np.where(l[u]<0,l[u]*rep,l[u]/rep)
            l/=temperature; k=np.argsort(-l)[:top_k]; p=np.exp(l[k]-l[k[0]]); p/=p.sum(); c=np.cumsum(p); m=(c-p)<top_p
            k,p=k[m],p[m]/p[m].sum(); t=int(rng.choice(k,p=p))
            if t==6562: break
            g.append(t); 
            for (kn,_),v in zip(s.kv,o[1:]): past[kn]=v
            e=s.emb.run(None,{"input_ids":np.array([[t]],np.int64)})[0]; n+=1
        st=np.array([[x for x in g[1:] if x<6561]+[4299]*3],np.int64)
        return s.dec.run(None,dict(speech_tokens=np.concatenate([ptok,st],1),speaker_embeddings=spk,speaker_features=feat))[0].squeeze(),24000
