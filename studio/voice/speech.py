"""Speech to text with word times, on the CPU, without an account.
  words(x, sr) -> [(word, start, end)]     text(x, sr) -> str     ready() -> bool
Model: NVIDIA Parakeet 110M CTC int8 (CC-BY-4.0) from the sherpa-onnx GitHub releases, fetched by setup.sh. It reads 114 s in about 4 s.
It finds which word is where (about 80 ms steps). The exact starts come afterwards from sound/fix_words.py."""
import os, re, functools, numpy as np
D = os.environ.get('YT_ASR_MODEL') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models/asr')
LAG = .06      # a letter lights up a little after its sound has begun
def ready(): return all(os.path.exists(f'{D}/{f}') for f in ('model.int8.onnx', 'tokens.txt'))
@functools.lru_cache(1)
def _net():
    if not ready(): raise RuntimeError(f'speech model missing in {D}: run studio/setup.sh')
    import sherpa_onnx; return sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=D + '/model.int8.onnx', tokens=D + '/tokens.txt', num_threads=os.cpu_count() or 2)
def words(x, sr=16000):
    x = np.asarray(x, np.float32)
    if sr != 16000:
        from math import gcd; from scipy.signal import resample_poly; g = gcd(sr, 16000); x = resample_poly(x, 16000 // g, sr // g).astype(np.float32)
    r = _net(); s = r.create_stream(); s.accept_waveform(16000, np.r_[np.zeros(4800, np.float32), x, np.zeros(4800, np.float32)]); r.decode_stream(s); o = []; dur = len(x) / 16000
    for t, a in zip(s.result.tokens, s.result.timestamps):
        a = min(dur, max(0., a - .3 - LAG))
        if t.startswith((' ', '\u2581')) or not o: o.append([t.strip(' \u2581'), a, a])
        else: o[-1][0] += t
        o[-1][2] = a + .12
    o = [q for q in o if re.search(r'\w', q[0])]
    for q, n in zip(o, o[1:]): q[2] = min(q[2], n[1])
    return [(re.sub(r'(.)\1{2,}', r'\1', w), round(a, 3), round(max(a + .03, b), 3)) for w, a, b in o]
def text(x, sr=16000): return ' '.join(w[0] for w in words(x, sr))
if __name__ == '__main__':
    import sys, subprocess
    for f in sys.argv[1:]: y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32); print(f, '|', text(y))
