"""Start/stop the qwen3-tts C server and request clips (localhost only)."""
import json,os,subprocess,time,urllib.request,io,numpy as np,soundfile as sf
B=os.path.dirname(os.path.abspath(__file__))
class Qwen:
    def __init__(s,model="qwen3-vd",port=8871,quant="--quant-mixed-cpu"):
        s.port=port; s.log=open(f"{B}/{model}.log","w")
        s.p=subprocess.Popen([f"{B}/src/qwen3-tts-c/qwen_tts","-d",f"{B}/models/{model}",quant,"--serve",str(port)]+(["--voice-design"] if model.endswith("vd") else []),stdout=s.log,stderr=s.log,cwd=f"{B}/src/qwen3-tts-c")
        for _ in range(300):
            try: urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://127.0.0.1:{port}/v1/health",timeout=2); break
            except urllib.error.HTTPError: break
            except Exception:
                if s.p.poll() is not None: raise RuntimeError("qwen server died, see log")
                time.sleep(.5)
    def gen(s,**kw):
        r=urllib.request.Request(f"http://127.0.0.1:{s.port}/v1/tts",json.dumps(kw).encode(),{"Content-Type":"application/json"})
        try: b=urllib.request.build_opener(urllib.request.ProxyHandler({})).open(r,timeout=600).read()
        except urllib.error.HTTPError as e: raise RuntimeError(e.read().decode())
        return sf.read(io.BytesIO(b),dtype="float32")
    def rss(s):
        import psutil; m=psutil.Process(s.p.pid).memory_info(); return m.rss/1e9
    def close(s): s.p.terminate(); s.p.wait()
