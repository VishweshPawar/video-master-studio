"""Voice audio -> mouth openness per frame (30 fps).  python lipsync.py ../episodes/shorter [voice.wav]
openness = loudness of the vowel band (250-3000 Hz) x a vowel weight (hiss such as s/f/t closes the mouth), with fast attack, slower release, zero in pauses.
Each value is measured over the time its video frame is on screen: frame k covers k/30 .. (k+1)/30."""
import sys, json, os, numpy as np, soundfile as sf
from dsp import *
from timeline import Episode
FPS = 30
def openness(x, n0, nf, att=.6, rel=.58, per_line=None):
    """x mono at 48k, frames n0..n0+nf"""
    h = SR // FPS; v = bp(x, 250, 3000); lo = bp(x, 250, 1100); hi = hp(x, 3800); f = lambda y: np.array([rms(y[max(0, (n0 + k) * h):(n0 + k + 1) * h]) if (n0 + k) * h < len(y) else 0 for k in range(nf)])
    V, L, H = f(v), f(lo), f(hi); ref = np.percentile(V[V > V.max() * .05], 88) if V.max() > 1e-4 else 1
    w = np.clip(1.15 - .9 * H / (V + 1e-6), .15, 1) * (.75 + .25 * np.clip(L / (V + 1e-6), 0, 1)); o = np.clip(V / ref, 0, 1.15) ** .75 * w; o[V < ref * .07] = 0; o = np.maximum(o, .8 * np.r_[o[1:], 0])      # lips open a frame before the sound, as real ones do
    out = np.zeros(nf); s = 0
    for i, q in enumerate(o): s += (q - s) * (max(att, .85 if q > .5 else att) if q > s else rel + .3 * (q == 0)); out[i] = s if s > .06 else 0
    return np.clip(out, 0, 1)
def build(ep, voice):
    if voice.ndim == 2: voice = voice.mean(1)
    R = {}
    for i, l in enumerate(ep.lines):
        if l['speaker'] == 'narrator': continue
        a, z = int(l['start'] * FPS) - 1, int(np.ceil(l['end'] * FPS)) + 2; nx = ep.lines[i + 1]['start'] if i + 1 < len(ep.lines) else 1e9; z = min(z, int(nx * FPS)); a = max(0, a); x = voice.copy() if 0 else voice
        o = openness(x, a, max(1, z - a)); o[-1] = 0; tr = R.setdefault(l['speaker'], {})
        for k, q in enumerate(o): tr[a + k] = max(tr.get(a + k, 0), round(float(q), 3))
    out = {}
    for c, tr in R.items():                                              # explicit zeros at both ends of every run, so interpolation never leaves the mouth ajar
        ks = sorted(tr); full = dict(tr)
        for k in ks: full.setdefault(k - 1, 0.); full.setdefault(k + 1, 0.)
        out[c] = [[round(k / FPS, 4), full[k]] for k in sorted(full) if k >= 0]
    return out
if __name__ == '__main__':
    ep = Episode(sys.argv[1]); x, sr = sf.read(sys.argv[2] if len(sys.argv) > 2 else f'{sys.argv[1]}/voice/voice.wav')
    if x.ndim == 2: x = x.mean(1)
    if sr != SR: from scipy.signal import resample_poly; from math import gcd; g = gcd(SR, sr); x = resample_poly(x, SR // g, sr // g)
    o = build(ep, x); json.dump(o, open(f'{sys.argv[1]}/lipsync.json', 'w')); print({c: (len(v), 'mean open', round(float(np.mean([q[1] for q in v])), 2)) for c, v in o.items()})
