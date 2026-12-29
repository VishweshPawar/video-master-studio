"""Small helpers for the shot list of "I Trained at Noon" (same as in Forty Jars)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); EPD = os.path.join(HERE, '../../studio/episodes/noon'); D = math.pi / 180
sys.path.insert(0, os.path.join(HERE, '../../studio/sound'))
from timeline import Episode
EPI = Episode(EPD, shots='none.json'); T = lambda q: EPI.at(q); S = []
def fr(t, H, fov=36, az=0, y=None, sx=.5, sy=.42):
    """camera that shows point t at screen (sx,sy), H studs high in the frame; az 0 = seen from +z, + = from +x; y = height of the camera"""
    d = H / (2 * math.tan(fov * D / 2)); y = t[1] if y is None else y; dy = y - t[1]; fl = math.sqrt(max(.01, d * d - dy * dy)); a = az * D
    pos = [t[0] + math.sin(a) * fl, y, t[2] + math.cos(a) * fl]; f = [t[i] - pos[i] for i in range(3)]; n = math.sqrt(sum(v * v for v in f)); f = [v / n for v in f]
    r = [-f[2], 0, f[0]]; rn = math.hypot(r[0], r[2]); r = [r[0] / rn, 0, r[2] / rn]; u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    ox = (.5 - sx) * H * 9 / 16; oy = (sy - .5) * H; look = [t[i] + r[i] * ox + u[i] * oy for i in range(3)]
    return dict(pos=[round(v, 3) for v in pos], look=[round(v, 3) for v in look], fov=fov)
def cam(pos, look, fov): return dict(pos=list(pos), look=list(look), fov=fov)
def shot(at, size, why, c, light, set, **k): s = dict(id=f'S{len(S) + 1:02d}', at=at, set=set, light=light, size=size, why=why, cam=c); s.update(k); S.append(s); return s
def move(c, type, why, to, from_t, dur, ease='inout'): c = dict(c); c['move'] = dict(type=type, to=to, from_t=from_t, dur=dur, ease=ease, why=why); return c
def A(id, pos, yaw, *acts, **k): d = dict(id=id, pos=pos, yaw=yaw, acts=[dict(q) for q in acts]); d.update(k); return d
def a(at, pose, face, look=None, **k): d = dict(at=at, pose=pose, face=face, look=look); d.update(k); return d
def P(type, pos=(0, 0, 0), **k): d = dict(type=type, pos=list(pos), id=k.pop('id', type)); d.update(k); return d
def x(at, cue, gain=None, **k):      # gain: 0 = as loud as the cue is meant to be, -20 = half of that; the mixer wants a plain factor
    d = dict(at=at, cue=cue); d.update({} if gain is None else dict(gain=round(10 ** (gain / 40), 2))); d.update(k); return d
def go(t0, p0, t1, p1, e='linear'): return [[t0, p0, e], [t1, p1, e]]
# ---- the valley: things are placed above the ground, so a height above the sea has to be changed first (same land as studio/engine/src/noon.js)
def sm(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)
def land(x, z):
    h = 30 * (1 - sm((math.hypot(x, z + 100) - 44) / 32))
    for a_, b, c, r in [(74, -22, 13, 24), (92, 14, 17, 27), (76, 52, 12, 23), (-92, -40, 16, 34), (-104, 20, 20, 36), (-88, 72, 12, 28), (120, -60, 22, 40), (-60, -150, 20, 40), (70, -160, 24, 44)]:
        u = 1 - math.hypot(x - a_, z - b) / r; h += c * sm(u) if u > 0 else 0
    rv = abs(x - rx(z)); k = sm((rv - 3.6) / 3.4)
    if rv < 7.5: v = min(h, max(0, h - 3)) - 2.4; h = v + (h - v) * k
    return h - 8 * sm((z - 96) / 26) if z > 96 else .17 if math.hypot(x, z) < 15.5 else h
def rx(z): return 27 + 7 * math.sin(z / 24) + max(0, -z - 20) * .95
def rel(p): return [round(p[0], 3), round(p[1] - land(p[0], p[2]), 3), round(p[2], 3)]              # real height -> height above the ground there
def arc(t0, p0, t1, p1, h, n=16):    # a throw, real heights
    t0, t1 = T(t0), T(t1); return [[round(t0 + (t1 - t0) * i / n, 3), rel([p0[k] + (p1[k] - p0[k]) * i / n + (4 * h * (i / n) * (1 - i / n) if k == 1 else 0) for k in range(3)]), 'linear'] for i in range(n + 1)]
def w(line, word, off=0, nth=0):
    """the moment a word is said: w('L07','sea') -> 'L07.w16' """
    import re
    c = lambda q: re.sub(r"[^a-z0-9]", '', q.lower()); h = [i for i, q in enumerate(EPI.words[line]) if c(q['w']) == c(word)]; return f"{line}.w{h[nth]}" + (f'{off:+.2f}' if off else '')
def allow(*q): return [dict(who=a_, what=t, why=y) for a_, t, y in q]
def still(id, pos, yaw, pose='stand', f='neutral', look=None, **k): return A(id, pos, yaw, a(0, pose, f, look), **k)
