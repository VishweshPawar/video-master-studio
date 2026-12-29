"""Forced alignment of a known text to one line of speech, no guessing of words.
  B = PocketSphinx phone aligner (BSD, comes complete with pip). Always used.
  A = wav2vec2-base-960h CTC (Apache-2.0; models/wav2vec2_fp32.onnx, 378 MB from Hugging Face). OPTIONAL second opinion; used when the file is there.
  words(text) -> spoken tokens;  w2v(x16, toks), sphinx(x16, toks) -> [(start, end)] seconds per token, or None"""
import os, re, json, functools, numpy as np
H = os.path.dirname(os.path.abspath(__file__)) + '/models/'; HAVE_W2V = any(os.path.exists(H + f) for f in ('wav2vec2_fp32.onnx', 'wav2vec2_int8.onnx'))
SAY = {'29': 'twenty nine', '3': 'three', 'hmm': 'hm'}
def spoken(w): w = re.sub(r"[^a-z0-9'\- ]", '', w.lower().replace('\u2019', "'")).replace('-', ' ').strip(); return SAY.get(w, w)
def squeeze(w): return re.sub(r'(.)\1{2,}', r'\1', w)
@functools.lru_cache(1)
def _net():
    import onnxruntime as ort
    o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1; o.enable_cpu_mem_arena = False; return ort.InferenceSession(next(H + f for f in ('wav2vec2_fp32.onnx', 'wav2vec2_int8.onnx') if os.path.exists(H + f)), o, providers=['CPUExecutionProvider']), json.load(open(H + 'wav2vec2_vocab.json'))
def w2v(x, toks):
    if not HAVE_W2V: return [None] * len(toks)
    """CTC Viterbi. -> [(start, end, mean prob)]"""
    net, V = _net(); y = np.r_[np.zeros(3200), x, np.zeros(3200)].astype(np.float32); y = (y - y.mean()) / (y.std() + 1e-7); L = net.run(None, {net.get_inputs()[0].name: y[None]})[0][0]; L = L - np.logaddexp.reduce(L, 1)[:, None]
    seq, own = [], []
    for i, w in enumerate(toks):
        if i: seq.append(V['|']); own.append(-1)
        for c in squeeze(w).upper().replace(' ', '|'): seq.append(V.get(c, 0)); own.append(i)
    S = [0]; O = [-1]
    for c, o in zip(seq, own): S += [c, 0]; O += [o, -1]
    T_, K = len(L), len(S); D = np.full((T_, K), -1e9); P = np.zeros((T_, K), int); D[0, 0] = L[0, 0]; D[0, 1] = L[0, S[1]]
    for t in range(1, T_):
        for k in range(K):
            c = [(D[t - 1, k], k)] + ([(D[t - 1, k - 1], k - 1)] if k else []) + ([(D[t - 1, k - 2], k - 2)] if k > 1 and S[k] and S[k] != S[k - 2] else []); b = max(c); D[t, k] = b[0] + L[t, S[k]]; P[t, k] = b[1]
    k = K - 1 if D[-1, -1] > D[-1, -2] else K - 2; path = []
    for t in range(T_ - 1, -1, -1): path.append(k); k = P[t, k]
    path = path[::-1]; hop = .02; out = []
    for i in range(len(toks)):
        f = [t for t, k in enumerate(path) if O[k] == i]; out.append((f[0] * hop - .2, f[-1] * hop + hop - .2, float(np.exp(np.mean([L[t, S[path[t]]] for t in f])))) if f else None)
    return out
OOV = {'whoa': 'W OW', 'mm': 'M', 'hm': 'HH AH M', "wasn't": 'W AA Z AH N T', 'yummy': 'Y AH M IY', "statue's": 'S T AE CH UW Z', 'max': 'M AE K S', 'stilts': 'S T IH L T S'}
L2S = [('tch', 'CH'), ('igh', 'AY'), ('eau', 'OW'), ('sh', 'SH'), ('ch', 'CH'), ('th', 'TH'), ('ph', 'F'), ('wh', 'W'), ('ck', 'K'), ('ng', 'NG'), ('qu', 'K W'), ('ee', 'IY'), ('ea', 'IY'), ('oo', 'UW'), ('ou', 'AW'), ('ow', 'OW'), ('oa', 'OW'), ('ai', 'EY'), ('ay', 'EY'), ('oy', 'OY'), ('oi', 'OY'), ('au', 'AO'), ('aw', 'AO'), ('er', 'ER'), ('ir', 'ER'), ('ur', 'ER'), ('ar', 'AA R'), ('or', 'AO R'), ('a', 'AE'), ('b', 'B'), ('c', 'K'), ('d', 'D'), ('e', 'EH'), ('f', 'F'), ('g', 'G'), ('h', 'HH'), ('i', 'IH'), ('j', 'JH'), ('k', 'K'), ('l', 'L'), ('m', 'M'), ('n', 'N'), ('o', 'AA'), ('p', 'P'), ('q', 'K'), ('r', 'R'), ('s', 'S'), ('t', 'T'), ('u', 'AH'), ('v', 'V'), ('w', 'W'), ('x', 'K S'), ('y', 'IY'), ('z', 'Z')]
def guess(w):
    """rough phones for an invented name: good enough to find its place, the text is already known"""
    w = re.sub(r'([^aeiou])e$', r'\1', re.sub(r"[^a-z]", '', w)) or 'a'; w = re.sub(r'([bcdfghjklmnpqrstvwxz])\1', r'\1', w); o = []
    while w: k, p = next(q for q in L2S if w.startswith(q[0])); o.append(p); w = w[len(k):]
    return ' '.join(o)
@functools.lru_cache(1)
def _ps():
    from pocketsphinx import Decoder
    return Decoder(samprate=16000, loglevel='FATAL', beam=1e-200, wbeam=1e-150, pbeam=1e-200, bestpath=False)
def sphinx(x, toks):
    d = _ps(); y = np.r_[np.zeros(3200), x, np.zeros(3200)]; y = y + np.random.default_rng(0).normal(0, 2e-4, len(y)); y = (np.clip(y / np.abs(y).max() * .8, -1, 1) * 32767).astype('<i2').tobytes(); W = [squeeze(w).split() for w in toks]
    for w in sum(W, []):
        if not d.lookup_word(w):
            d.add_word(w, OOV.get(w) or guess(w), True)
    try:
        d.set_align_text(' '.join(sum(W, []))); d.start_utt(); d.process_raw(y, full_utt=True); d.end_utt(); G = [s for s in (d.seg() or []) if not re.match(r'^(<|\[|\+)', s.word) and s.word != '(NULL)']
    except Exception: return None
    if len(G) != sum(map(len, W)): return None
    o = []; i = 0
    for w in W: o.append((G[i].start_frame / 100 - .2, (G[i + len(w) - 1].end_frame + 1) / 100 - .2)); i += len(w)
    return o
