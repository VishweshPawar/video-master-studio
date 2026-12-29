"""Sound effects, all original: synthesis (noise, modal, stick-slip models) layered with single notes from the MIT soundfont bank
and crowd voices generated with Kokoro. 48 kHz.
  make('pop', variant=1, dur=None) -> (audio [n] or [n,2], hit_seconds)   `hit` = the moment inside the sound that must land on the event
  python sfx.py            writes lib/<cue>_<v>.wav + lib/report.json and prints the measured table"""
import os, sys, json, glob, zlib, functools, numpy as np, soundfile as sf
from dsp import *
from bank import note, vari, _load, IDX
HERE = os.path.dirname(os.path.abspath(__file__)); SFX, AMB = {}, {}
def cue(*names):
    def d(f):
        for n in names: SFX[n] = f
        return f
    return d
def amb(name):
    def d(f): AMB[name] = f; return f
    return d
def noise(r, n): return r.standard_normal(int(n))
def buf(s, st=False): return np.zeros((N(s), 2) if st else N(s))
def modal(freqs, amps, taus, dur, phase=0):
    t = T(N(dur)); return sum(a * np.sin(2 * np.pi * f * t + phase * k) * np.exp(-t / d) for k, (f, a, d) in enumerate(zip(freqs, amps, taus))) * np.clip((dur - t) / (dur * .3), 0, 1)
def m(x): return x.mean(1) if x.ndim == 2 else x
def wood(r, f=420, dur=.18, hard=1.0):
    """knock on wood: contact noise + 4 damped plate modes"""
    k = np.array([1, 1.53, 2.31, 3.42]) * r.uniform(.98, 1.02, 4)
    x = modal(f * k, [1, .7, .45, .3], [.035, .026, .018, .012], dur); c = bp(noise(r, N(dur)), 900, 6500) * exp_env(N(dur), .0004, .0035) * 1.3 * hard
    return x + c
def low_thump(f0, f1, dur, tau, glide=.03):
    t = T(N(dur)); return np.tanh(1.6 * osc(f1 + (f0 - f1) * np.exp(-t / glide)) * np.minimum(1, t / .0015) * np.exp(-t / tau)) * np.clip((dur - t) / (dur * .35), 0, 1)
def sat(x, d=2.0): return np.tanh(x * d) / np.tanh(d)

@cue('whoosh')
def whoosh(r, v, dur):
    d = dur or [.42, .30, .62][v]; n = N(d); u = np.linspace(0, 1, n); pk = [.55, .5, .6][v]
    bell = np.exp(-((u - pk) / .22) ** 2); fc = 260 + [2300, 3400, 1500][v] * bell                     # passes by: up then down (doppler-like)
    a = tvbp(noise(r, n), fc, 1.3) * hump(n, pk, 2.2); b = tvbp(noise(r, n), fc * 2.6, 2.2) * hump(n, pk, 3) * .35
    low = lp(noise(r, n), 220) * hump(n, pk, 2) * 1.4; x = norm(a) + b / 3 + low * .5
    p = np.linspace(-.55, .55, n) * (1 if v % 2 == 0 else -1); return pan(x, 0) * np.stack([1 - np.maximum(p, 0), 1 + np.minimum(p, 0)], 1), d * pk
@cue('pop')
def pop(r, v, dur):
    d = .16; n = N(d); t = T(n); lo, hi = [(330, 880), (420, 1180), (240, 640)][v]          # lips/cork: pressure step, then a small cavity opening (pitch goes UP)
    x = osc(lo + (hi - lo) * (1 - np.exp(-t / .016))) * exp_env(n, .0012, .026) + .35 * osc(2 * (lo + (hi - lo) * (1 - np.exp(-t / .012)))) * exp_env(n, .001, .012)
    c = bp(noise(r, n), 700, 5000) * exp_env(n, .0003, .004) * .7; puff = bp(noise(r, n), 250, 1400) * exp_env(n, .004, .03) * .16
    return x + c + puff + .5 * low_thump(190, 95, d, .03), 0
def slide_whistle(r, d, m0, m1, curve, vib=6.5, breath=.10):
    """slide whistle: harmonics of a stopped pipe with breath noise that follows the pitch, plus a real flute sample played with the same speed curve"""
    n = N(d); u = np.linspace(0, 1, n); mm = m0 + (m1 - m0) * curve(u); wob = .28 * np.sin(2 * np.pi * vib * T(n)) * np.clip(u * 3 - .4, 0, 1)
    f = 440 * 2 ** ((mm + wob - 69) / 12); e = np.minimum(1, T(n) / .012) * np.minimum(1, (d - T(n)) / .04) * (.8 + .2 * np.sin(2 * np.pi * vib * T(n)))
    x = osc(f) + .16 * osc(3 * f) + .05 * osc(2 * f) + .03 * osc(5 * f); br = tvbp(noise(r, n), f * 1.02, 9) * 1.0 + tvbp(noise(r, n), f * 3, 5) * .35
    fl = m(_note_raw('flute', 76)); y = vari(fl[N(.03):], f / 659.26); y = np.pad(y, (0, max(0, n - len(y))))[:n]
    return (x * .42 + br / 4 * breath * 6 + norm(y) * .5) * e
def _note_raw(name, midi):
    from bank import _note
    return _note(name, float(midi), 80)
@cue('shrink_slide')
def shrink(r, v, dur, end_pop=True):
    d = dur or [.62, .85, 1.1][v]; m0, m1 = [(86, 64), (84, 59), (88, 57)][v]; cv = lambda u: u ** 1.35
    x = buf(d + .5); place(x, slide_whistle(r, d, m0, m1, cv), 0, .62)
    k = max(4, int(15 * d))                                                                        # wooden gliss under it: marimba steps down the same path
    for i in range(k):
        u = (i + .3) / k; place(x, m(note('marimba', round(m0 - 12 + (m1 - m0) * cv(u)), .12, 70 + 20 * r.random())), u * d, .38)
    n = N(d); rub = tvbp(noise(r, n), 900 * 2 ** (-2.0 * np.linspace(0, 1, n)), 5) * hump(n, .4) * .12; place(x, rub, 0)
    if end_pop: place(x, pop(r, 0, None)[0], d - .015, .55); place(x, low_thump(150, 70, .25, .05), d - .01, .4)            # tiny landing "bip"
    return x, 0
@cue('grow_rise')
def grow(r, v, dur, end_pop=True):
    d = dur or [.6, .85, 1.1][v]; m0, m1 = [(60, 84), (57, 86), (55, 88)][v]; cv = lambda u: u ** .8
    x = buf(d + .9); place(x, slide_whistle(r, d, m0, m1, cv, breath=.12), 0, .45); sc = [0, 2, 4, 7, 9]; steps = [m0 + 12 * o + s for o in range(3) for s in sc if 12 * o + s <= m1 - m0]
    for i, q in enumerate(steps): place(x, m(note('harp', q, .5, 85)), d * (i / len(steps)) ** 1.1, .5); place(x, m(note('pizz', q, .2, 80)), d * (i / len(steps)) ** 1.1, .3)
    n = N(d); place(x, norm(tvbp(noise(r, n), 400 * 2 ** (3.4 * np.linspace(0, 1, n)), 1.5)) * np.linspace(0, 1, n) ** 2, 0, .22)
    if end_pop: place(x, pop(r, 1, None)[0], d - .01, .8)
    place(x, m(note('glock', m1 + 12 if m1 + 12 < 104 else m1, .6, 80)), d - .01, .28); place(x, low_thump(120, 60, .3, .06), d - .01, .5)
    return x, 0
@cue('shrink_slide_np')
def _s_np(r, v, dur): return shrink(r, v, dur, False)
@cue('grow_rise_np')
def _g_np(r, v, dur): return grow(r, v, dur, False)
@cue('boing')
def boing(r, v, dur):
    d = [.75, .55, .95][v]; n = N(d); t = T(n); f0 = [104, 139, 82][v]                         # ruler/jaw harp: buzzy string, mouth-like filter wobbling faster as it dies
    f = f0 * (1 + .55 * np.exp(-t / .035)) * (1 + .035 * np.sin(2 * np.pi * np.cumsum(7 + 9 * t / d) / SR) * np.exp(-t / d)); ph = np.cumsum(f) / SR
    src = sum(np.sin(2 * np.pi * k * ph) / k ** .8 for k in range(1, 26)); w = 520 + 900 * (.5 + .5 * np.cos(2 * np.pi * np.cumsum(8 + 11 * t / d) / SR)) * np.exp(-t / (d * .8)) + 300 * np.exp(-t / .05)
    x = tvbp(src, w, 3.2) + .35 * tvbp(src, w * 2.4, 4) + .28 * lp(src, 260); x = fade(norm(x) * exp_env(n, .001, d * .27), 0, .2); tw = wood(r, 330, .1) * .45; place(x, tw, 0)
    return x, 0
@cue('thud')
def thud(r, v, dur):
    """body on ground. The weight sits below 130 Hz, but the knock at 220-900 Hz is what a phone speaker plays"""
    d = .55; f = [(125, 52), (150, 64), (98, 43)][v]; x = low_thump(*f, d, [.075, .06, .11][v], .025) * .62
    k = [235, 290, 185][v]; place(x, sat(modal([k, k * 1.62, k * 2.44, k * 3.6], [1, .85, .6, .35], [.045, .034, .022, .013], .3, .7), 2.2), 0, .95); n = N(.16)
    place(x, bp(noise(r, n), 260, 1500, 1) * exp_env(n, .0008, .020), 0, .85); place(x, bp(noise(r, N(.35)), 400, 3200) * exp_env(N(.35), .02, .06), .012, .09)   # knock, then dust
    return x, 0
@cue('ding')
def ding(r, v, dur):
    """struck golden bowl: six partial pairs (each pair slightly detuned, so it shimmers), no partial dominates, felt-mallet strike. Not a beep."""
    f = [523, 587, 440][v]; d = 1.3; ra = np.array([1, 1.504, 2.0, 2.74, 3.76, 5.1]); x = sum(modal([f * q * (1 - e), f * q * (1 + e)], [a, a * .8], [tau, tau * .9], d, 1.1 * i) for i, (q, a, tau, e) in enumerate(zip(ra, [.42, .5, .55, .5, .36, .2], [.42, .36, .30, .20, .12, .07], [.0011, .0016, .0021, .0018, .0025, .003])))
    x *= np.minimum(1, T(len(x)) / .0012); place(x, bp(noise(r, N(.03)), 500, 4200) * exp_env(N(.03), .0008, .006), 0, .9); place(x, m(note('celesta', round(69 + 12 * np.log2(f * 2 / 440)), .5, 70)), 0, .9)
    w = m(convolve(x, room_ir(.7, .01, 4500, seed=15)))[:len(x)]; return fade(lp(x + .25 * w, 6500), .0003, .4), 0
def _crowd(tag): return [f for f in sorted(glob.glob(f'{HERE}/assets/crowdsrc/{tag}_*.flac') or glob.glob(f'{HERE}/assets/crowdsrc/{tag}_*.ogg'))]
@functools.lru_cache(100)
def _voice(f):
    from scipy.signal import resample_poly
    x, sr = sf.read(f); x = resample_poly(x, 2, 1) if sr == 24000 else x; i = np.argmax(np.abs(x) > .03); return x[max(0, i - 200):]
@cue('gasp_crowd')
def gasp(r, v, dur):
    x = buf(1.7, 1); n_in = [9, 7, 11][v]
    for i in range(n_in):                                                                     # in-breaths: noise through open-vowel formants, pitch of the noise rises
        d = r.uniform(.28, .5); n = N(d); k = r.uniform(.85, 1.35); y = noise(r, n) * hump(n, .72, 1.6); g = np.linspace(.9, 1.12, n)
        y = tvbp(y, 900 * k * g, 3) + .8 * tvbp(y, 1750 * k * g, 5) + .35 * tvbp(y, 3300 * k * g, 5); place(x, pan(norm(y), r.uniform(-.8, .8)), abs(r.normal(0, .045)), .2)
    for i, f in enumerate(r.permutation(_crowd('gasp'))[:[6, 4, 9][v]]):
        y = vari(_voice(str(f)), np.full(N(.75), r.uniform(.9, 1.2))); y = fade(y[:N(.8)], .004, .25); place(x, pan(norm(y), r.uniform(-.8, .8)), .10 + abs(r.normal(0, .07)), .26)
    w = convolve(hp(x, 180), room_ir(.55, .012, 5500, seed=3))[:N(1.7)]; return fade(x * .75 + w * .30, .001, .35), 0
def walla(r, d, k=16, rate=(.88, 1.15)):
    """many different people talking at once; every voice filtered as if a few metres away, words not understandable"""
    fs_ = _crowd('walla'); x = buf(d, 1)
    for i in range(k):
        t = -r.uniform(0, 3); p = r.uniform(-.95, .95); far = r.uniform(.3, 1)
        while t < d:
            y = _voice(fs_[r.integers(len(fs_))]); y = vari(y, np.full(int(len(y) / 1.2), r.uniform(*rate))); y = y[r.integers(0, len(y) // 2):]; y = fade(lp(y, 900 + 2200 * far, 1), .04, .08); place(x, pan(norm(y), p), t, .16 * far); t += len(y) / SR + r.uniform(.05, .6)
    w = convolve(x, room_ir(.8, .015, 3500, seed=5))[:len(x)]; return hp(x * .6 + w * .5, 170)
@cue('crowd_murmur')
def murmur(r, v, dur): d = dur or 2.6; x = walla(r, d, [16, 12, 22][v]); return x * hump(len(x), .3, .6)[:, None], 0
@cue('cheer')
def cheer(r, v, dur):
    d = dur or [2.6, 2.0, 3.2][v]; x = buf(d, 1)
    for i, f in enumerate(list(r.permutation(_crowd('cheer'))) + list(r.permutation(_crowd('cheer')))[:[8, 2, 14][v]]):
        y = _voice(str(f)); y = vari(y, np.full(int(len(y) / .8), r.uniform(.82, 1.18))); place(x, pan(norm(fade(y, .005, .1)), r.uniform(-.9, .9)), abs(r.normal(0, .12)) + (i // 9) * .28, .2)
    ap = _load('applause').astype(float); q = IDX['applause']['notes'][v % 3]; a = ap[q[2]:q[2] + N(d)]; e = np.minimum(1, T(len(a)) / .25)[:, None]; place(x, a * e, .08, .42 / max(1e-6, np.abs(a).max()) * .9)
    w = convolve(x, room_ir(.6, .012, 5000, seed=4))[:len(x)]; return fade(x * .8 + w * .3, .002, .9), 0
@cue('heartbeat')
def heart(r, v, dur):
    per = [.86, .72, 1.0][v]; k = 2 if dur is None else max(1, int(round(dur / per))); x = buf(per * k + .1)
    def b(f, g, tau):                                                                          # chest thump: sub + an octave/12th made by saturation, so phones reproduce it
        y = sat(low_thump(f * 1.5, f, .3, tau, .02), 2.5); y = .5 * y + 1.15 * sat(modal([f * 2.7, f * 4.1, f * 6.1], [1, .85, .5], [.055, .04, .026], .3), 2.2) + bp(noise(r, len(y)), 150, 600) * exp_env(len(y), .002, .018) * .5; return lp(y, 1100) * g
    for i in range(k): place(x, b(58, 1, .075), i * per); place(x, b(72, .7, .05), i * per + .29 * per ** .5)
    return x, 0
@cue('clock_tick')
def tick(r, v, dur):
    per = [.5, .4, .3][v]; k = 4 if dur is None else max(1, int(round(dur / per))); x = buf(per * k)
    for i in range(k):
        n = N(.09); f = 1 if i % 2 == 0 else .82; y = modal(np.array([1850, 2920, 4310, 910]) * f, [.6, .5, .3, .7], [.009, .006, .004, .014], .09) + bp(noise(r, n), 2200, 8000) * exp_env(n, .0002, .0018) * .9
        y += .5 * m(np.resize(note('woodblock', 76 if i % 2 == 0 else 72, None, 60)[:n], (n, 1))) if IDX.get('woodblock') else 0; place(x, y, i * per, 1 - .12 * (i % 2))
    return x, 0
@cue('door_creak')
def creak(r, v, dur):
    d = dur or [1.1, .8, 1.5][v]; n = N(d); u = np.linspace(0, 1, n); rate = 38 + 95 * np.clip(hump(n, [.65, .4, .75][v], 1.2) + .22 * smooth_noise(r, n, 9), 0, 1.4)
    ph = np.cumsum(rate) / SR; idx = np.flatnonzero(np.diff(np.floor(ph)) > 0); s = np.zeros(n); s[idx] = r.uniform(.5, 1, len(idx)); s = np.convolve(s, np.exp(-np.arange(200) / 25), 'full')[:n]     # stick-slip pulses
    x = sum(a * tvbp(s, np.clip(f * (1 + .1 * u + .06 * smooth_noise(r, n, 5)), 60, 9000), q) for f, a, q in ((560, 1, 9), (1130, .9, 12), (1980, .55, 14), (3150, .3, 12), (260, .5, 5)))
    return fade(norm(x) * (.35 + .65 * hump(n, .6, .7)) + .02 * bp(noise(r, n), 400, 3000), .01, .08), 0
@cue('door_slam')
def slam(r, v, dur):
    x = buf(1.1); place(x, thud(r, 2, None)[0], 0, 1); place(x, wood(r, 190, .3, 1.6), 0, .75); place(x, wood(r, 310, .2, 1.0), .009, .5)
    for i in range(4): place(x, bp(noise(r, N(.05)), 1200, 5200) * exp_env(N(.05), .0005, .008), .045 + i * .043 + r.uniform(0, .012), .22 * .6 ** i)                # latch and frame rattle
    w = m(convolve(x, room_ir(.5, .008, 3200, seed=7 + v)))[:len(x)]; return fade(x + .35 * w, .0003, .25), 0
def step1(r, v, k=1.0):
    """one shoe on stone: heel knock, short thump, sole scuff. k = body size (small feet are lighter and higher)"""
    f = r.uniform(.9, 1.12) / k ** .5; y = buf(.17); place(y, low_thump(210 * f, 105 * f, .12, .016, .010), 0, .45); place(y, modal(np.array([410, 690, 1130]) * f, [1, .7, .4], [.011, .008, .005], .06), 0, .75)
    n = N(.05); place(y, bp(noise(r, n), 500 * f, 2900 * f) * exp_env(n, .0005, .0055), 0, 1.0); n = N(.085); place(y, bp(noise(r, n), 1500, 5200) * exp_env(n, .016, .018), .014 + .006 * v, .22); return y
@cue('step')
def step(r, v, dur): return step1(r, v, 1.0), 0
@cue('step_small')
def step_s(r, v, dur): return step1(r, v, .42), 0
@cue('footsteps_run')
def steps(r, v, dur):
    per = [.155, .175, .135][v]; d = dur or 1.1; k = max(2, int(d / per)); x = buf(k * per + .2)
    for i in range(k): place(x, step1(r, i % 3, .8), i * per + r.uniform(-.006, .006) * (i > 0), r.uniform(.75, 1) * (1 if i % 2 else .86))
    return x, 0
def cricket(r, f, d, rate):
    n = N(d); x = np.zeros(n); t0 = r.uniform(0, .6)
    while t0 < d - .1:
        for k in range(r.integers(3, 5)):                                                     # one chirp = 3-4 wing strokes ~ 16 ms apart
            q = N(.0125); place(x, osc(f * (1 + .015 * np.linspace(1, -1, q))) * np.sin(np.pi * np.linspace(0, 1, q)) ** 1.2, t0 + k * .0175)
        t0 += rate * r.uniform(.93, 1.1) + (r.uniform(.4, 1.2) if r.random() < .12 else 0)
    return x
@cue('crickets')
def crickets(r, v, dur):
    d = dur or 1.8; x = buf(d, 1); place(x, pan(cricket(r, 4350, d, .42), -.35), 0, .8)
    for i in range(3 + v): place(x, pan(lp(cricket(r, r.uniform(3900, 4900), d, r.uniform(.38, .55)), 6000), r.uniform(-.9, .9)), 0, r.uniform(.12, .3))
    return fade(x * .8, .05, .25), 0
def bird(r, kind):
    if kind == 0: segs = [(r.uniform(3300, 4200), r.uniform(-900, 900), r.uniform(.05, .09)) for _ in range(r.integers(3, 6))]            # sparrow-like chips
    elif kind == 1: segs = [(3600, -250, .16), (2900, -120, .24)]                                                                       # two-note tit call
    else: b = r.uniform(2600, 3400); segs = [(b + 350 * (k % 2), 180, .045) for k in range(r.integers(6, 11))]                             # trill
    x = buf(sum(s[2] + .035 for s in segs) + .05); t = 0
    for f, g, d in segs:
        n = N(d); u = np.linspace(0, 1, n); fr = f + g * u + 160 * np.sin(np.pi * u); y = (osc(fr) + .12 * osc(2 * fr)) * hump(n, .35, 1); place(x, y, t); t += d + .035
    return x
@cue('birds')
def birds(r, v, dur):
    d = dur or 2.2; x = buf(d, 1); t = .02
    while t < d - .5: y = bird(r, r.integers(3)); p = r.uniform(-.9, .9); g = r.uniform(.25, .8); place(x, pan(y, p), t, g); t += len(y) / SR + r.uniform(.05, .55)
    w = convolve(x, room_ir(.9, .03, 6000, seed=9))[:len(x)]; return fade(x + .3 * w, .003, .3), 0
def wind_n(r, d, lo=240, hi=620):
    n = N(d); g = .55 + .45 * smooth_noise(r, n, .7); out = []
    for c in range(2): fc = lo + (hi - lo) * np.clip(g + .2 * smooth_noise(r, n, 1.5), 0, 1.3); out.append((tvbp(noise(r, n), fc, 1.4) + .25 * tvbp(noise(r, n), fc * 2.3, 9) + .4 * lp(noise(r, n), 180)) * (.35 + .65 * g))
    return np.stack(out, 1)
@cue('wind')
def wind(r, v, dur): d = dur or 2.4; x = wind_n(r, d); return x * hump(len(x), .45, .9)[:, None], 0
@cue('splat')
def splat(r, v, dur):
    d = .55; n = N(d); x = bp(noise(r, n), 250, 2400) * exp_env(n, .0008, .035) * 1.1 + low_thump(210, 85, d, .045) * .8 + hp(noise(r, n), 3200) * exp_env(n, .0004, .009) * .3
    for i in range([9, 6, 14][v]):                                                              # wet bits: small bubbles (rising sine chirps) after the slap
        q = N(r.uniform(.018, .05)); f = r.uniform(420, 1500); place(x, osc(f * np.linspace(1, r.uniform(1.4, 2.3), q)) * exp_env(q, .003, .012), .02 + abs(r.normal(0, .09)), r.uniform(.12, .4))
    return x, 0
@cue('record_scratch')
def scratch(r, v, dur):
    g = buf(3.0)                                                                                 # a short groove of our own (bank instruments), dragged by hand under the needle
    for i in range(12): place(g, m(note('uke', 60 + [0, 4, 7, 12][i % 4], .2, 90)), i * .11, .7); place(g, m(note('pizz', 48 + [0, 7][i % 2], .2, 90)), i * .11, .6)
    g += bp(noise(r, len(g)), 500, 5000) * .22; pts = [([0, .09, .16, .27, .36, .62], [1.0, 1.0, -3.4, 4.6, -2.2, 0]), ([0, .05, .15, .25, .5], [1, 4.8, -4.2, 2.0, 0]), ([0, .12, .2, .3, .42, .5, .8], [1, -4, 5, -3, 3.4, -1, 0])][v]
    d = pts[0][-1] + .02; n = N(d); sp = np.interp(T(n), *pts); pos = N(1.0) + np.cumsum(sp); x = np.interp(pos, np.arange(len(g)), g) * np.minimum(1, np.abs(sp) ** .8); x += bp(noise(r, n), 1200, 7000) * np.abs(np.gradient(sp)) * 180 * .02
    x = bp(sat(norm(x), 1.8), 180, 7500); w = m(convolve(x, room_ir(.3, .005, 4000)))[:n]; return fade(x + .15 * w, .001, .02), 0
@cue('riser')
def riser(r, v, dur):
    d = dur or [1.8, 1.2, 2.6][v]; n = N(d); u = np.linspace(0, 1, n); g = u ** 2.1; x = buf(d + .03, 1)
    for c in range(2): x[:n, c] += norm(tvbp(noise(r, n), 260 * 2 ** (4.0 * u), 2.2)) * g * .34
    for k, q in enumerate([52, 59, 64, 71]):                                                    # tremolo strings bending up a fourth, getting faster and louder
        s = note('trem', q, None, 80); y = vari(s, 2 ** (5 * u ** 1.6 / 12)); y = np.pad(y, ((0, max(0, n - len(y))), (0, 0)))[:n]; x[:n] += y / max(1e-6, np.abs(y).max()) * g[:, None] * .3
    t = 0; 
    while t < d - .03: place(x, pan(m(note('taiko', 48, .1, 80)), 0), t, .35 * (t / d) ** 1.3 + .05); t += .21 - .13 * (t / d)
    rc = _load('revcym').astype(float); rc = rc[max(0, len(rc) - n):]; x[n - len(rc):n] += rc * .35 * np.linspace(0, 1, len(rc))[:, None]
    return fade(x, .01, .012), d
@cue('hit')
def hit(r, v, dur):
    x = buf(1.9, 1); root = [36, 38, 33][v]
    for q, g in ((root + 12, .5), (root + 19, .4), (root + 24, .45), (root + 27, .35)): place(x, note('spicc', q, .18, 95), 0, g)
    place(x, stereo(m(note('timp', root + 12 if root + 12 < 56 else root, None, 110))), 0, .55); place(x, stereo(m(note('taiko', 48, None, 100))), 0, .5); place(x, stereo(thud(r, v, None)[0]), 0, .5)
    k = _load('orchkit').astype(float); q = [q for q in IDX['orchkit']['notes'] if q[0] == 57][0]; place(x, k[q[2]:q[2] + q[3]], 0, .22); w = convolve(x, room_ir(1.1, .012, 4200, seed=11))[:len(x)]; return fade(x + .22 * w, .0003, .7), 0
@cue('sparkle')
def sparkle(r, v, dur):
    x = buf(1.7, 1); sc = [[84, 88, 91, 96, 100, 103], [86, 90, 93, 98, 102], [91, 88, 95, 91, 100, 96, 103]][v]
    for i, q in enumerate(sc): place(x, pan(m(note('celesta', q, .5, 80)), -.6 + 1.2 * i / len(sc)), i * .055 + r.uniform(0, .008), .55); place(x, pan(m(note('glock', q, .6, 70)), .6 - 1.2 * i / len(sc)), i * .055 + .012, .22)
    for i in range(14): f = r.uniform(5200, 9000); q = N(.09); place(x, pan(osc(np.full(q, f)) * exp_env(q, .002, .022), r.uniform(-1, 1)), .05 + r.uniform(0, .7), .035)
    w = convolve(x, room_ir(1.2, .015, 9000, seed=13))[:len(x)]; return fade(x + .35 * w, .0005, .5), 0

# ---------- extra foley (beyond the contract list; used by the episode's sound sheet) ----------
def metal(r, f, d, bright=1.0, k=9):
    ra = np.cumprod(np.r_[1, r.uniform(1.18, 1.62, k - 1)]); return modal(f * ra, .9 ** np.arange(k) * bright ** np.arange(k), d / (1 + .55 * np.arange(k)), d * 3.2, 1.7)
@cue('clang')
def clang(r, v, dur): x = metal(r, [410, 300, 560][v], .28, .97); place(x, bp(noise(r, N(.03)), 1500, 9000) * exp_env(N(.03), .0002, .003), 0, 1.0); place(x, thud(r, 1, None)[0], 0, .6); return x, 0
@cue('metal_roll')
def mroll(r, v, dur):
    d = dur or 1.4; n = N(d); x = np.zeros(n); t = 0
    while t < d - .05: place(x, metal(r, r.uniform(340, 520), .05, .85, 5)[:N(.14)], t, r.uniform(.25, .6)); t += r.uniform(.05, .11) * (1 + t / d)
    return fade(x * .6 + norm(lp(noise(r, n), 420)) * (.3 + .15 * np.sin(2 * np.pi * 5 * T(n))) * .5, .02, .2), 0
def water_n(r, d, lo=350, hi=5200, bub=60):
    n = N(d); o = []
    for c in range(2):
        y = bp(noise(r, n), lo, hi, 1) * (.75 + .25 * smooth_noise(r, n, 11))
        for i in range(int(bub * d)): q = N(r.uniform(.012, .05)); f = np.exp(r.uniform(np.log(380), np.log(1900))); place(y, osc(f * np.linspace(1, r.uniform(1.1, 1.8), q)) * exp_env(q, .003, .012), r.uniform(0, d), r.uniform(.3, 1.5))
        o.append(y)
    return np.stack(o, 1)
@cue('water_jet')
def jet(r, v, dur): d = dur or 1.8; n = N(d); x = water_n(r, d, 500, 9000, 20); e = np.minimum(1, T(n) / .05) * (1 + .8 * np.exp(-T(n) / .12)); x = x * e[:, None]; place(x, stereo(splat(r, 2, None)[0]), 0, 1.2); return fade(x, .001, .4), 0
@cue('splash')
def splash(r, v, dur):
    d = [.9, .7, 1.2][v]; n = N(d); x = water_n(r, d, 400, 7000, 45) * (exp_env(n, .006, d * .2) + .15 * hump(n, .4))[:, None]; place(x, stereo(low_thump(170, 60, .3, .06)), 0, 1.4); return fade(x, .0005, .2), 0
@cue('crack')
def crack(r, v, dur):
    x = buf(.5)
    for t, g, f in ((0, 1, 900), (.018, .55, 1300), (.047, .75, 700), (.09, .3, 1700), (.14, .2, 1100)): place(x, wood(r, f, .08, 2.4), t * [1, .7, 1.3][v], g)
    for i in range(26): t = .02 + abs(r.normal(0, .11)); place(x, wood(r, r.uniform(1100, 2900), .03, 2.5), t, .34 * np.exp(-t / .1) * r.uniform(.4, 1))      # fibres tearing after the snap
    place(x, thud(r, 1, None)[0][:N(.3)], 0, .45); return fade(x, .0002, .08), 0
@cue('scribble')
def scribble(r, v, dur):
    d = dur or .55; n = N(d); s = np.abs(np.sin(2 * np.pi * [5.5, 7, 4][v] * T(n) + .6 * smooth_noise(r, n, 6))) ** .7; x = tvbp(noise(r, n), 1900 + 1700 * s, 1.2) * s; return fade(norm(x) * .8 + .1 * bp(noise(r, n), 300, 900) * s, .005, .03), 0
@cue('honk')
def honk(r, v, dur):
    """rubber bulb horn: a brass reed that wakes up a little late, squeezed twice; pitch sags as the air runs out"""
    x = buf(.62)
    for j, (t, d) in enumerate(((0, .15), (.21, .27))):
        n = N(d); u = np.linspace(0, 1, n); f = [298, 340, 262][v] * (1 + .10 * (1 - np.exp(-u * d / .018)) - .13 * u ** 2 - .03 * j) * (1 + .012 * smooth_noise(r, n, 60)); ph = np.cumsum(f) / SR; br = .55 + .45 * np.minimum(1, u * d / .03); s = sum(np.sin(2 * np.pi * k * ph + .4 * k) * br ** k / k ** .75 for k in range(1, 15))
        y = 1.0 * bp(s, 380, 980, 1) + .55 * bp(s, 1150, 1900, 1) + .4 * lp(s, 420); y = norm(sat(norm(y), 1.4)) + bp(noise(r, n), 600, 3000) * .05; place(x, fade(y * hump(n, .4, .5), .012, .05), t, .75 + .2 * j)
    return lp(x, 3600, 2), 0
@cue('toy_car')
def toycar(r, v, dur):
    """wind-up tin car: ratchet clicks, a soft gear whirr that speeds up and slows down, wheels on paving. Leaves 1.5-4 kHz mostly free for the voice"""
    d = dur or 1.6; n = N(d); sp = .6 + .4 * hump(n, .5, .7); rate = 27 * sp * (1 + .05 * smooth_noise(r, n, 9)); ph = np.cumsum(rate) / SR; x = np.zeros(n); k = np.flatnonzero(np.diff(np.floor(ph)) > 0)
    for i, a in enumerate(k): f = 1 if i % 3 else .8; q = modal([780 * f, 1290 * f, 2150 * f], [1, .6, .22], [.006, .004, .0025], .03) + bp(noise(r, N(.03)), 700, 3000) * exp_env(N(.03), .0003, .002) * .5; place(x, q, a / SR, r.uniform(.55, 1))
    g = 118 * sp * (1 + .01 * smooth_noise(r, n, 14)); gp = np.cumsum(g) / SR; whirr = sum(np.sin(2 * np.pi * h * gp + h * h) / h for h in (2, 3, 4, 5, 6, 7)); x = x + whirr * .10 + bp(noise(r, n), 250, 1100) * (.7 + .3 * smooth_noise(r, n, 16)) * .16; return fade(x * (.45 + .55 * hump(n, .45, .8)), .04, .2), 0
@cue('wood_clatter')
def clatter(r, v, dur):
    x = buf(.95); t = 0
    for i in range([6, 5, 8][v]): place(x, wood(r, r.uniform(300, 620), .2, 1.2), t, .9 * .78 ** i); t += .15 * .82 ** i * r.uniform(.8, 1.2)
    return x, 0
@cue('grate_rip')
def rip(r, v, dur):
    x = buf(1.3); n = N(.22); s = sum(a * tvbp(noise(r, n), np.linspace(f, f * 1.5, n), 16) for f, a in ((620, 1), (1480, .8), (2570, .5))); place(x, norm(s) * hump(n, .8), 0, .5)
    place(x, clang(r, 1, None)[0], .16, .9); place(x, slam(r, 0, None)[0], .16, .7); place(x, metal(r, 520, .12)[:N(.5)], .33, .3); place(x, metal(r, 470, .1)[:N(.5)], .47, .18); return fade(x, .001, .2), .16
@cue('metal_strain')
def strain(r, v, dur):
    x = m(np.asarray(creak(r, v, dur or 1.0)[0])); y = norm(hp(x, 500)); y = y + .6 * norm(np.convolve(y, metal(r, 480, .07)[:N(.2)], 'full')[:len(y)]); return y, 0
@cue('crunch')
def crunch(r, v, dur):
    x = buf(.9)
    for k in range(3):
        for i in range(16): q = N(.012); place(x, bp(noise(r, q), r.uniform(700, 1800), r.uniform(3500, 7500)) * exp_env(q, .0003, .0025), k * .28 + abs(r.normal(0, .035)), r.uniform(.3, 1))
    return x, 0
@cue('drip')
def drip(r, v, dur):
    x = buf(.7, 1); q = N(.06); f = [1050, 1400, 820][v]; y = osc(f * (1 + .7 * np.linspace(0, 1, q) ** 2)) * exp_env(q, .001, .014); place(x, stereo(y), .0, .8); w = convolve(x, room_ir(1.6, .03, 5000, seed=17))[:len(x)]; return x + .5 * w, 0
@cue('squeak')
def squeak(r, v, dur):
    """dry wood under load: stick-slip pulses through three wood resonances"""
    d = dur or [.26, .20, .32][v]; n = N(d); u = np.linspace(0, 1, n); rate = [150, 190, 120][v] * (1 + .9 * np.sin(np.pi * u) ** 1.5 + .08 * smooth_noise(r, n, 30)); ph = np.cumsum(rate) / SR; s = np.zeros(n); k = np.flatnonzero(np.diff(np.floor(ph)) > 0); s[k] = r.uniform(.4, 1, len(k)); s = np.convolve(s, np.exp(-np.arange(120) / 14), 'full')[:n]
    x = sum(a * tvbp(s, f * (1 + .12 * np.sin(np.pi * u)), q) for f, a, q in ((620, 1, 6), (1240, .8, 8), (2250, .4, 9))); return fade(norm(x) * (hump(n, .45, .9) ** .8) + .03 * bp(noise(r, n), 500, 3500) * hump(n, .5), .006, .04), 0
def bubble(r, f, d=.09):
    n = N(d); u = np.linspace(0, 1, n); y = osc(f * (.75 + .9 * u ** 1.6)) * exp_env(n, .012, d * .35); place(y, bp(noise(r, N(.012)), 500, 2600) * exp_env(N(.012), .0004, .003), d * .55, .25); return y      # thick film swells, then bursts
@cue('soup_bubbles')
def soup(r, v, dur):
    """thick green soup: slow round blops 260-1000 Hz with a second formant and a wet skin burst (audible on a phone)"""
    d = dur or 2.0; x = buf(d + .2, 1); t = .03
    while t < d - .1:
        f = np.exp(r.uniform(np.log(260), np.log(760))); L = r.uniform(.055, .12); y = bubble(r, f, L); y = y + .35 * bubble(r, f * 2.05, L)[:len(y)]; place(x, pan(y, r.uniform(-.5, .5)), t, r.uniform(.3, .9)); t += r.uniform(.05, .26) if r.random() < .75 else r.uniform(.02, .04)
    return fade(x + stereo(lp(noise(r, len(x)), 420)) * .012, .01, .15), 0
@cue('slurp')
def slurp(r, v, dur):
    d = dur or [.42, .34, .55][v]; n = N(d); u = np.linspace(0, 1, n); fl = .55 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(24 + 16 * u + 6 * smooth_noise(r, n, 20)) / SR)) * r.uniform(.8, 1); fl = np.convolve(fl, np.ones(90) / 90, 'same')
    x = (tvbp(noise(r, n), 700 + 1500 * u ** 1.5, 3) + .5 * tvbp(noise(r, n), 2300 + 1500 * u, 4)) * fl * hump(n, .7, 1); x = norm(x)
    for i in range(6): place(x, bubble(r, r.uniform(500, 1100), .04), r.uniform(.05, d - .06), .35)
    return fade(x, .01, .03), 0
@cue('gulp')
def gulp(r, v, dur):
    """throat: closes (pitch drops), a hole of silence, opens with a wet click and a rising blop"""
    n = N(.24); u = np.linspace(0, 1, n); f = [400, 470, 340][v] * np.where(u < .45, 1 - .5 * np.sin(np.pi / 2 * u / .45), .5 + .9 * np.clip((u - .52) / .4, 0, 1)); e = np.where(u < .45, np.sin(np.pi * np.clip(u / .45, 0, 1)) ** .8 * .6, np.sin(np.pi * np.clip((u - .52) / .48, 0, 1)) ** .7)
    x = (osc(f) + .55 * osc(2 * f) + .25 * osc(3 * f)) * e + tvbp(noise(r, n), 2.2 * f, 3) * e * .12; place(x, bp(noise(r, N(.02)), 600, 2600) * exp_env(N(.02), .0005, .004), .52 * .24, .5); return x, 0
@cue('crack_small')
def crack_s(r, v, dur):
    x = buf(.3)
    for t, g, f in ((0, 1, 1250), (.022, .5, 1900), (.05 + .02 * v, .35, 1500)): place(x, wood(r, f, .06, 2.0), t, g)
    return x, 0
# ---------- ambiences: seamless loops (tail cross-faded into the head) ----------
def loopify(x, xf=1.2): k = N(xf); w = np.sin(np.linspace(0, np.pi / 2, k))[:, None]; y = x[:-k].copy(); y[:k] = y[:k] * w + x[-k:] * np.sqrt(1 - w ** 2); return y
def _air(r, d, f=700, tilt=1): return np.stack([lp(hp(noise(r, N(d)), 90, 1), f, 1) for _ in range(2)], 1)
@amb('day')
def a_day(r, d):
    x = norm(_air(r, d, 420)) * .10 + norm(wind_n(r, d, 300, 700)) * .05; t = .3
    while t < d - 1: y = lp(bird(r, r.integers(3)), 6500, 1); place(x, pan(y, r.uniform(-1, 1)), t, r.uniform(.03, .13)); t += r.uniform(.35, 1.5)
    return x + convolve(x, room_ir(1.0, .04, 5000, seed=21))[:len(x)] * .25
@amb('golden')
def a_gold(r, d): x = a_day(r, d) * .7; place(x, pan(cricket(r, 4600, d, .5), .7), 0, .018); return x
@amb('night')
def a_night(r, d):
    x = norm(_air(r, d, 300)) * .08
    for i in range(6): place(x, pan(cricket(r, r.uniform(3900, 4900), d, r.uniform(.4, .6)), r.uniform(-1, 1)), 0, r.uniform(.02, .10))
    return x
@amb('room')
def a_room(r, d):
    n = N(d); t = T(n); x = norm(_air(r, d, 330)) * .11 + np.stack([lp(np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t + 1) + .25 * np.sin(2 * np.pi * 300 * t), 600)] * 2, 1) * .012       # fridge hum
    for i in range(int(d)): y = m(note('woodblock', 77, None, 50)); place(x, pan(hp(y, 900), .5), i * 1.0 + .3, .020 if i % 2 else .015)
    return x
@amb('crowd')
def a_crowd(r, d): return a_day(r, d) * .6 + walla(r, d, 18) * .3
@amb('drain')
def a_drain(r, d):
    x = norm(water_n(r, d, 260, 3200, 70)) * .22 + norm(_air(r, d, 160)) * .12; t = .5
    while t < d - 1: place(x, drip(r, r.integers(3), None)[0], t, r.uniform(.04, .12)); t += r.uniform(.6, 1.7)
    return x * .7 + convolve(x, room_ir(1.8, .03, 3200, seed=23, size=2))[:len(x)] * .5
@amb('drain_quiet')
def a_dq(r, d): return lp(a_drain(r, d), 1100, 1) * .55
@amb('stream')
def a_stream(r, d): return norm(water_n(r, d, 500, 6500, 45)) * .2
AMB_ALIAS = {'dusk': 'golden', 'kitchen': 'room', 'square': 'day'}

VAR = 3
LEVEL = {'crowd_murmur': -8, 'birds': -10, 'crickets': -9, 'wind': -10, 'footsteps_run': -4, 'step': -4, 'step_small': -6, 'clock_tick': -8, 'sparkle': -5}      # peak targets in dBFS (default -2)
@functools.lru_cache(30)
def make(name, variant=0, dur=None):
    v = variant % VAR; r = np.random.default_rng(zlib.crc32(f"{name.replace('_np', '')}{v}".encode())); x, h = SFX[name](r, v, dur); x = hp(np.asarray(x, float), 32); a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    if h == 0:                                                                                  # first audible sample = the event
        i = max(0, int(np.argmax(a > a.max() * .03)) - 12); x = x[i:]
    return fade(norm(x, db(LEVEL.get(name.replace('_np', ''), -2))), .0003, .004).astype(np.float32), h
@functools.lru_cache(4)
def ambience(name, dur=14.0):
    name = AMB_ALIAS.get(name, name); r = np.random.default_rng(zlib.crc32(name.encode())); return loopify(hp(AMB[name](r, dur + 1.2), 40))
def stats(x):
    y = m(x) if x.ndim == 2 else x; X = np.abs(np.fft.rfft(y)) ** 2; f = np.fft.rfftfreq(len(y), 1 / SR); c = np.cumsum(X) / X.sum(); a = np.abs(y); e = env_follow(y, .001, .01); on = int(np.argmax(a > a.max() * .1)) / SR; pk = np.argmax(e) * 48 / SR
    b = lambda lo, hi: 10 * np.log10(X[(f >= lo) & (f < hi)].sum() / X.sum() + 1e-9); fl = np.exp(np.mean(np.log(X[(f > 100) & (f < 12000)] + 1e-20))) / np.mean(X[(f > 100) & (f < 12000)])
    return dict(dur=round(len(y) / SR, 2), peak=round(float(todb(np.abs(x).max())), 1), rms=round(float(todb(rms(y))), 1), onset_ms=round(on * 1000, 1), attack_to_peak_ms=round((pk - on) * 1000), centroid=int((X * f).sum() / X.sum()), f50=int(f[np.searchsorted(c, .5)]), f95=int(f[np.searchsorted(c, .95)]), lo_200=round(b(20, 200)), mid=round(b(200, 2000)), hi=round(b(2000, 20000)), flat=round(float(fl), 3), dc=round(float(y.mean()), 5))
import sfx_alp                                                              # the alpine world adds its cues to the same tables
import sfx_jars                                                             # and the town of the forty jars
if __name__ == '__main__':
    os.makedirs(HERE + '/lib', exist_ok=True); rep = {}
    only = sys.argv[1:]
    for n in [k for k in SFX if not k.endswith('_np')] + ['amb_' + a for a in AMB]:
        if only and n not in only: continue
        for v in range(1 if n.startswith('amb_') else VAR):
            x = ambience(n[4:]) if n.startswith('amb_') else make(n, v)[0]; sf.write(f'{HERE}/lib/{n}_{v}.wav', x, SR, subtype='PCM_16'); s = rep[f'{n}_{v}'] = stats(x)
            if v == 0 or only: print(f"{n+'_'+str(v):18s}", ' '.join(f'{k}={q}' for k, q in s.items()))
    if not only: json.dump(rep, open(HERE + '/lib/report.json', 'w'), indent=0)
