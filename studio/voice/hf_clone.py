#!/usr/bin/env python3
"""New lines in a stored voice, made on Hugging Face (Qwen/Qwen3-TTS voice clone). Nothing is downloaded but the result.
  python3 hf_clone.py dad "New text." out.wav
  python3 hf_clone.py --batch lines.json OUTDIR [--hours 2]     lines.json: [{"id": "L01", "voice": "dad", "text": "..."}]
Batch keeps trying while the service is busy and keeps finished lines, so the same command continues where it stopped.
Exit: 0 all done | 3 free daily allowance used up | 4 still busy after --hours | 1 refused or broken.   See references/voices.md
Needs qwen-qwen3-tts.hf.space allowed and a Hugging Face read token as a network secret for that host (or in HF_TOKEN)."""
import json,os,re,subprocess,sys,time,uuid
H='https://qwen-qwen3-tts.hf.space'; R=os.path.dirname(os.path.abspath(__file__))+'/refs/'
VOICES=dict(   # sample refs/<name>_anchor.wav and the exact words it says
 dad="I fixed the kitchen door, I washed the car, and I made dinner for everybody. So now I would really like to know who left the lights on all day.",
 grandma="Okay, listen to me for a second, because I have something to tell you. It happened right here, on this street, and I still can't believe it. Do you want to know what it was?")
T=os.environ.get('HF_TOKEN'); AUTH=['-H',f'Authorization: Bearer {T}'] if T else []
def sh(*a,limit=600):
    r=subprocess.run(['curl','-sSf','--max-time',str(limit),*AUTH,*a],capture_output=True,text=True)
    if r.returncode: raise RuntimeError('request failed: '+r.stderr.strip()[:300])
    return r.stdout
def post(path,data): return sh('-H','Content-Type: application/json','-d',json.dumps(data),H+path)
def clone(name,text,out):
    fn=[i for i,d in enumerate(json.loads(sh(H+'/config'))['dependencies']) if d.get('api_name')=='generate_voice_clone'][0]
    up=json.loads(sh('-F',f'files=@{R}{name}_anchor.wav',H+'/gradio_api/upload'))[0]; sess=uuid.uuid4().hex[:10]
    post('/gradio_api/queue/join',{'data':[{'path':up,'meta':{'_type':'gradio.FileData'}},VOICES[name],text,'English',False,'1.7B'],'fn_index':fn,'session_hash':sess})
    msg=[json.loads(l[6:]) for l in sh('-N',H+'/gradio_api/queue/data?session_hash='+sess,limit=3600).splitlines() if l.startswith('data: ')]
    done=next((m for m in msg if m.get('msg')=='process_completed'),None)
    if not (done and done.get('success') and done['output']['data'][0]):
        raise RuntimeError('no audio: '+str((done or {}).get('output',{}).get('error','no answer'))+''.join(' | '+m['log'] for m in msg if m.get('msg')=='log'))
    sh('-o',out+'.part',done['output']['data'][0]['url']); os.replace(out+'.part',out)   # a broken download never counts as finished
def kind(e):
    """quota = only the daily reset helps, refused = waiting does not help, busy = try again"""
    if re.search(r'exceeded your|quota',e,re.I): return 'quota'
    return 'refused' if re.search(r'InvalidAccessToken|error: 40[13]\b|unauthori[sz]ed|forbidden',e,re.I) else 'busy'
def reset(e):
    m=re.search(r'(?:(\d+) days?, )?(\d+):(\d\d):(\d\d)',e); return sum(int(x or 0)*y for x,y in zip(m.groups(),(86400,3600,60,1))) if m else None
def batch(lines,out,hours):
    bad=[l.get('id','?') for l in lines if l.get('voice') not in VOICES or not l.get('text') or not re.fullmatch(r'[\w-]+',l.get('id',''))]
    if bad or len({l['id'] for l in lines})<len(lines): print('fix lines.json: id (unique), voice and text needed.',*bad); return 1
    os.makedirs(out,exist_ok=True); end=time.time()+hours*3600; wait,refused=60,0
    todo=[l for l in lines if not os.path.exists(f"{out}/{l['id']}.wav")]
    while todo:
        l=todo[0]; print(f"{len(lines)-len(todo)} of {len(lines)} done, now {l['id']}",flush=True)
        try: clone(l['voice'],l['text'],f"{out}/{l['id']}.wav"); todo.pop(0); wait,refused=60,0; continue
        except (RuntimeError,ValueError,LookupError) as x: e=str(x)
        k=kind(e); print(f'  {k}: {e[:300]}',flush=True); pause=wait
        if k=='refused':
            refused+=1
            if refused==3: print('Refused three times: a new read token, or the owner\'s own audio.'); return 1
        if k=='quota':
            pause=reset(e)
            if pause is not None: pause=max(pause,wait)   # without a token it says 0:00:00 for minutes: never hammer it
            if pause is None or time.time()+pause>end: print('Daily allowance used up. Finished lines are kept. Run the same command again '+(f'in {pause//3600} h {pause%3600//60} min.' if pause else 'tomorrow.')); return 3
        if time.time()+pause>end: print('Still busy. Finished lines are kept, run the same command again.'); return 4
        time.sleep(pause); wait=min(wait*2,600)
    print(f'all {len(lines)} lines are in {out}'); return 0
def main(a):
    if a[:1]==['--batch'] and len(a) in (3,5) and (len(a)==3 or a[3]=='--hours'): return batch(json.load(open(a[1],encoding='utf8')),a[2],float(a[4]) if len(a)==5 else 2)
    if len(a)!=3 or a[0] not in VOICES: sys.exit(f"usage: hf_clone.py {'|'.join(VOICES)} \"text\" out.wav   or   hf_clone.py --batch lines.json OUTDIR [--hours 2]")
    try: clone(*a)
    except RuntimeError as x: sys.exit(str(x))
    print('saved',a[2])
if __name__=='__main__': sys.exit(main(sys.argv[1:]))
