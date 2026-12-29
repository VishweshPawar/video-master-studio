"""Instrument bank: single notes from assets/*.flac, resampled to any pitch."""
import json, os, functools, numpy as np, soundfile as sf
from dsp import *
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
IDX = json.load(open(A + '/bank.json'))
def _f(name):
    p=f'{A}/{name}.flac'; return p if os.path.exists(p) else p[:-5]+'.ogg'
@functools.lru_cache(3)
def _load(name): return sf.read(_f(name), always_2d=True, dtype='float32')[0]
def vari(x, rate):
    """play x with a speed curve (array, one value per output sample)."""
    pos = np.cumsum(rate) - rate[0]; pos = pos[pos < len(x) - 2]; i = pos.astype(int); f = (pos - i)
    if x.ndim == 2: f = f[:, None]
    return x[i] * (1 - f) + x[i + 1] * f
@functools.lru_cache(40)
def _note(name, midi, vel):
    L = IDX[name]['notes']; n0 = min({n for n, *_ in L}, key=lambda n: abs(n - midi)); c = [q for q in L if q[0] == n0]
    q = min(c, key=lambda q: abs(q[1] - vel)); x = sf.read(_f(name), start=q[2], stop=q[2] + q[3], always_2d=True, dtype='float32')[0]
    r = 2 ** ((midi - n0 - IDX[name].get('cents', {}).get(str(n0), 0) / 100) / 12)
    if abs(r - 1) > 1e-4:
        if r > 1.02: x = lp(x, 21000 / r, 4)
        x = vari(x, np.full(int(len(x) / r), r))
    return x.astype(np.float32)
def note(name, midi, dur=None, vel=90, rel=.08):
    """one note; `dur` = held seconds, then a release of `rel` seconds. Quieter notes are also a little darker."""
    x = _note(name, float(midi), 110 if vel > 95 else 80 if vel > 62 else 45)
    if dur is not None and len(x) > N(dur + rel):
        x = x[:N(dur + rel)].copy(); r = N(rel); x[-r:] *= (np.cos(np.linspace(0, np.pi, r)) * .5 + .5)[:, None]
    g = (vel / 100) ** 1.4
    if vel < 70: x = lp(x, 1500 + 120 * vel, 1)
    return x * g
