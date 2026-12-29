"""Small helpers for the shot list of "Forty Jars" (same as in Nine Mountains)."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); EPD = os.path.join(HERE, '../../studio/episodes/jars'); D = math.pi / 180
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
