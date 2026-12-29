"""Sounds of the alpine world (episode nine): bells, giant footsteps, blizzard, snow, chalk, gate, goat. Pure synthesis, all original.
Loaded at the end of sfx.py. Every function returns (audio, hit_seconds) like the ones there."""
from sfx import *
from sfx import _air
from scipy import signal as _sg

def bell(f, d=3.2, strike=1.0, r=None, cow=0.0):
    """cast bell: hum, prime, minor third, fifth, nominal and three upper partials; cow = how tinny (short, detuned pair)"""
    p = [.5, 1, 1.19, 1.5, 2.0, 2.51, 2.98, 4.05]; a = [.42, .75, .5, .28, .9, .3, .32, .16]; t = np.array([1.5, 1.15, .75, .6, .55, .3, .24, .12]) * d / 3.2 * (1 - .55 * cow)
    x = modal(f * np.array(p), a, t, d); x += .5 * modal(f * np.array([1.004, 2.007, 3.0]), [.6, .6, .2], [.9 * d / 3.2, .4 * d / 3.2, .15], d)
    if cow: x += cow * modal(f * np.array([1.48, 2.62, 3.71, 5.3]), [.9, .7, .5, .3], [.12, .08, .05, .03], d)
    n = N(.02); place(x, bp(noise(r or np.random.default_rng(1), n), 1800, 9000) * exp_env(n, .0002, .0022), 0, 1.6 * strike); return x
MID = lambda k: 440 * 2 ** ((k - 69) / 12)
HERD = [50, 57, 62, 64, 66, 67, 69, 71, 73]                                 # nine bells, D major without its top D: that one is the tenth
@cue('bell_herd')
def bell_herd(r, v, dur):
    if v == 0:
        x = buf(3.6, 1); place(x, pan(bell(MID(50), 3.6, 1, r, .25), .15), 0, 1); place(x, pan(bell(MID(57), 2.8, .6, r, .2), -.2), .52, .5); place(x, pan(bell(MID(62), 2.2, .5, r, .2), .3), .86, .34)
    else:
        x = buf(3.0, 1); t = 0
        for i in range([0, 11, 8][v]): place(x, pan(bell(MID(HERD[(i * 4 + v) % 9]), 1.8, .8, r, .45), r.uniform(-.7, .7)), t, r.uniform(.45, .9) * (1 if i else 1.1)); t += r.uniform(.07, .2)
    return fade(x + .22 * convolve(x, room_ir(1.8, .03, 5200, seed=51, size=2.4))[:len(x)], .0003, .5), 0
@cue('bell_mid')
def bell_mid(r, v, dur): x = bell(MID([57, 59, 62][v]), 3.0, .7, r, .15); return fade(stereo(x) + .3 * convolve(x, room_ir(2.0, .04, 4200, seed=52, size=2.6))[:len(x)], .0003, .8), 0
@cue('bell_small')
def bell_small(r, v, dur):
    x = bell(MID(74), 3.4, .6, r); place(x, m(note('celesta', 86, 1.2, 74)), 0, .5); return fade(stereo(x) + .35 * convolve(x, room_ir(2.2, .02, 7000, seed=53, size=2.2))[:len(x)], .0003, 1.0), 0

def snow(r, d, dens=900, lo=700, hi=6500):
    """compressed snow: a cloud of tiny grains"""
    n = N(d); g = (r.random(n) < dens / SR) * r.exponential(1, n) * r.choice([-1, 1], n); return bp(_sg.oaconvolve(g, np.exp(-np.arange(N(.004)) / SR / .0009), 'same') + .02 * noise(r, n), lo, hi)
def crunch_step(r, d=.26, k=1.0):
    n = N(d); e = exp_env(n, .012, .05) + .6 * hump(n, .5, 2); return norm(snow(r, d, 2600, 500, 5200) * e) + .5 * k * norm(lp(noise(r, n), 260)) * exp_env(n, .004, .04)
@cue('snow_step')
def snow_step(r, v, dur): return fade(crunch_step(r, [.30, .26, .34][v]), .002, .05), 0
@cue('giant_step')
def giant_step(r, v, dur):
    d = 2.2; x = buf(d, 1); f0, f1 = [(82, 34), (92, 38), (74, 31)][v]
    y = buf(.9); place(y, low_thump(f0, f1, .9, .20, .05), 0, 1); place(y, sat(low_thump(f0 * 2.1, f1 * 2.4, .5, .08, .03), 2.5), 0, .95); place(x, stereo(norm(y)), 0, 1.0)      # saturation makes harmonics that a phone can play
    place(x, stereo(norm(crunch_step(r, .5))), .004, .8); n = N(1.4); rub = snow(r, 1.4, 260, 180, 1800) * exp_env(n, .02, .32); place(x, pan(norm(rub), .25), .05, .34)
    dust = lp(noise(r, N(1.9)), 1500, 1) * hump(N(1.9), .12, 1.4); place(x, pan(norm(dust), -.2), .06, .16)
    return fade(x + .25 * convolve(x, room_ir(1.3, .03, 1800, seed=54, size=3))[:len(x)], .0004, .5), 0
@cue('giant_step_soft')
def giant_soft(r, v, dur):
    d = 2.0; x = buf(d, 1); place(x, stereo(low_thump(64, 33, 1.1, .32, .08)), 0, .9); place(x, stereo(sat(low_thump(128, 78, .6, .14, .05), 2)), 0, .7); n = N(1.0); place(x, stereo(norm(snow(r, 1.0, 1800, 300, 2600) * hump(n, .22, 1.6))), 0, .6)
    return fade(x + .3 * convolve(x, room_ir(1.2, .03, 1500, seed=55, size=3))[:len(x)], .004, .5), 0

def storm_n(r, d, bright=1.0, slow=.35):
    """howling wind: three wandering resonances over a broad rush; stereo"""
    n = N(d); o = []
    for c in range(2):
        g = .62 + .38 * smooth_noise(r, n, slow * 3); a = sum(k * norm(tvbp(noise(r, n), f * (1 + .28 * smooth_noise(r, n, slow * 4)), q)) for f, q, k in ((330, 7, .8), (610, 9, .55), (1080, 11, .3 * bright)))
        o.append(a * g + norm(bp(noise(r, n), 120, 900, 1)) * .55 + norm(hp(noise(r, n), 2600, 1)) * .16 * bright * g)
    return np.stack(o, 1)
@amb('storm')
def a_storm(r, d): return storm_n(r, d)
@amb('storm_far')
def a_storm_far(r, d): return lp(storm_n(r, d, .3, .2), 420, 1)
@amb('alp')
def a_alp(r, d): return norm(_air(r, d, 500)) * .10 + norm(storm_n(r, d, .3, .2)) * .05
@cue('gust')
def gust(r, v, dur):
    d = dur or [1.5, 1.1, 1.8][v]; n = N(d); u = np.linspace(0, 1, n); e = hump(n, .38, 1.8); fc = 260 + 900 * e; o = [norm(tvbp(noise(r, n), fc * k, 2.6)) + .5 * norm(tvbp(noise(r, n), fc * 2.3 * k, 5)) + .25 * norm(hp(noise(r, n), 3000)) for k in (1, 1.07)]
    return fade(np.stack(o, 1) * e[:, None], .01, .2), 0
@cue('gust_stop')
def gust_stop(r, v, dur):
    d = .42; n = N(d); u = np.linspace(0, 1, n); e = (1 - u) ** 2.2; x = np.stack([norm(tvbp(noise(r, n), 1100 * (1 - .8 * u), 2.4)) for _ in range(2)], 1) * e[:, None]; y = buf(1.0, 1); place(y, x, 0, .8)
    k = N(.09); place(y, pan(bp(noise(r, k), 250, 1800) * exp_env(k, .008, .02), .3), .46, .5); return fade(y, .002, .2), 0                              # the flag drops against the pole
@cue('whip_snow')
def whip_snow(r, v, dur):
    d = [.75, .6, .9][v]; n = N(d); e = hump(n, .3, 2.4); x = np.stack([norm(tvbp(noise(r, n), 500 + 3200 * e, 1.6)) + .5 * norm(snow(r, d, 3500, 2200, 9000)) for _ in range(2)], 1) * e[:, None]; place(x, stereo(low_thump(130, 55, .3, .05)), .12, .5); return fade(x, .003, .15), 0
@cue('snow_slide')
def snow_slide(r, v, dur): d = dur or [.45, .55, .38][v]; n = N(d); return fade(norm(snow(r, d, 6000, 500, 6000) + .35 * bp(noise(r, n), 400, 2600)) * hump(n, .3, 1.2), .004, .1), 0
@cue('tumble')
def tumble(r, v, dur):
    x = buf(1.1); t = 0
    for i, g in enumerate([1, .6, .42, .25][: 3 + v % 2]): place(x, low_thump(150 - 15 * i, 62, .22, .045), t, g); place(x, norm(crunch_step(r, .24)), t, .6 * g); t += [.17, .15, .13, .1][i] * r.uniform(.9, 1.15)
    return fade(x, .0005, .2), 0
@cue('gate_rattle')
def gate_rattle(r, v, dur):
    x = buf(1.0, 1); t = 0
    for i in range(7): place(x, pan(wood(r, r.uniform(210, 330), .16, .7), r.uniform(-.3, .3)), t, r.uniform(.4, 1)); place(x, pan(metal(r, r.uniform(1500, 2300), .03)[:N(.12)], .3), t + .012, .14); t += r.uniform(.05, .13)
    return fade(x, .0005, .1), 0
@cue('bolt')
def bolt(r, v, dur):
    d = .8; x = buf(d); n = N(.16); s = norm(tvbp(noise(r, n), np.linspace(1500, 2600, n), 5)) * hump(n, .6, 1); place(x, s, 0, .35); place(x, metal(r, 620, .10)[:N(.5)], .16, .55); place(x, wood(r, 240, .22, 1), .16, .9); place(x, low_thump(140, 70, .25, .04), .16, .8); return fade(x, .001, .15), .16
@cue('postcard')
def postcard(r, v, dur):
    x = buf(.6)
    for t, g, lo, hi in ((0, 1, 700, 5200), (.055, .5, 900, 6500), (.10, .3, 1200, 7000)): n = N(.05); place(x, bp(noise(r, n), lo, hi) * exp_env(n, .0008, .010), t, g)
    place(x, wood(r, 520, .12, .8), .012, .45); return fade(x, .0004, .08), 0
@cue('creak_giant')
def creak_giant(r, v, dur):
    d = dur or [1.1, .9, 1.3][v]; n = N(d); u = np.linspace(0, 1, n); f = 17 + 16 * u + 5 * smooth_noise(r, n, 5); ph = np.cumsum(f) / SR; p = np.diff(np.floor(ph), prepend=0) * r.uniform(.6, 1, n)      # stone on stone: slow stick-slip pulses into big resonators
    x = sum(a * _sg.oaconvolve(p, modal([fr], [1], [tau], .5), 'full')[:n] for fr, a, tau in ((92, .5, .05), (171, .8, .04), (318, 1, .03), (540, .9, .02), (930, .5, .012))); x = norm(x) + .18 * norm(bp(noise(r, n), 200, 1400)) * np.abs(smooth_noise(r, n, 14))
    x = x * (.4 + .6 * hump(n, .55, .8)); return fade(stereo(x) + .3 * convolve(x, room_ir(1.0, .03, 1800, seed=56, size=3))[:n], .02, .15), 0
@cue('breath_giant')
def breath_giant(r, v, dur):
    d = dur or 1.6; n = N(d); e = hump(n, .28, 1.3); x = np.stack([norm(tvbp(noise(r, n), 230 + 160 * e, 2.2)) + .35 * norm(bp(noise(r, n), 700, 1900)) for _ in range(2)], 1) * e[:, None]; return fade(x, .03, .4), 0
@cue('pat')
def pat(r, v, dur):
    x = buf(.35); n = N(.05); place(x, bp(noise(r, n), 250, 1500) * exp_env(n, .0015, .010), 0, 1); place(x, low_thump(170 + 20 * v, 95, .12, .022), 0, .7); return fade(x, .0008, .05), 0
def chalk(r, d):
    n = N(d); f = 150 + 60 * np.linspace(0, 1, n); p = np.diff(np.floor(np.cumsum(f * (1 + .3 * smooth_noise(r, n, 30))) / SR), prepend=0); x = _sg.oaconvolve(p, modal([1900, 3300, 5200], [1, .7, .4], [.004, .003, .002], .03), 'full')[:n]
    y = (norm(x) * .5 + norm(bp(noise(r, n), 1400, 7000)) * .5) * hump(n, .35, .8); k = buf(d + .12); place(k, wood(r, 700, .1, 1.2), 0, .8); place(k, y, .012, .75); return k
@cue('chalk_long')
def chalk_long(r, v, dur): return fade(chalk(r, [.30, .27, .33][v]), .0004, .05), 0
@cue('chalk_short')
def chalk_short(r, v, dur): return fade(chalk(r, [.15, .13, .17][v]), .0004, .04), 0
@cue('watch_click')
def watch_click(r, v, dur):
    x = buf(.4)
    for t, f, g in ((0, 2900, 1), (.055, 2300, .6)): place(x, modal([f, f * 1.62, f * 2.4], [1, .6, .4], [.006, .004, .003], .08), t, g); n = N(.008); place(x, hp(noise(r, n), 2500) * exp_env(n, .0002, .0012), t, .8 * g)
    place(x, modal([5400, 7150], [1, .6], [.08, .05], .3), .055, .10); return fade(x, .0002, .05), 0
@cue('watch_snap')
def watch_snap(r, v, dur):
    x = buf(1.0, 1); n = N(.03); place(x, stereo(bp(noise(r, n), 900, 8000) * exp_env(n, .0003, .004)), 0, 1.2); q = N(.4); u = np.linspace(0, 1, q); place(x, stereo(osc(520 + 900 * np.exp(-u * 5)) * exp_env(q, .001, .06)), 0, .4)      # string twang
    w = N(.6); place(x, np.stack([1 - np.linspace(0, .7, w), np.ones(w) * .8], 1)[:, ::-1] * (norm(tvbp(noise(r, w), 700 + 1500 * hump(w, .4), 2)) * hump(w, .35, 1.8))[:, None], .05, .5); place(x, pan(modal([4300, 5900], [1, .6], [.2, .12], .7), -.5), .12, .16); return fade(x, .0003, .15), 0
@cue('cloth_rip')
def cloth_rip(r, v, dur):
    d = .5; n = N(d); u = np.linspace(0, 1, n); f = 60 + 260 * u; p = np.diff(np.floor(np.cumsum(f * (1 + .5 * smooth_noise(r, n, 40))) / SR), prepend=0) * r.uniform(.5, 1, n)
    x = _sg.oaconvolve(p, bp(noise(r, N(.006)), 900, 8000) * exp_env(N(.006), .0002, .0018), 'full')[:n]; y = norm(x) * (.5 + .5 * u) + .3 * norm(bp(noise(r, n), 1500, 7000)) * u; k = buf(.9); place(k, y * hump(n, .75, .6), 0, 1); w = N(.12); place(k, bp(noise(r, w), 200, 1500) * exp_env(w, .01, .03), .46, .7); return fade(k, .001, .1), .38
@cue('cloth_flap')
def cloth_flap(r, v, dur):
    x = buf(.9, 1); t = 0
    for i, g in enumerate((1, .7, .45)): n = N(.13); place(x, pan(tvbp(noise(r, n), 380 + 900 * hump(n, .3), 1.4) * hump(n, .28, 1.6), .2 * (-1) ** i), t, g); t += .15 + .03 * i
    return fade(x, .004, .1), 0
@cue('goat')
def goat(r, v, dur):
    d = [.75, .6, .9][v]; n = N(d); u = np.linspace(0, 1, n); f = 330 * (1 + .10 * np.sin(np.pi * u) - .12 * u) * (1 + .035 * np.sin(2 * np.pi * 8.5 * T(n))); ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k ** .9 for k in range(1, 18)) + .25 * noise(r, n); am = .55 + .45 * np.sin(2 * np.pi * 8.5 * T(n)) ** 2; x = formants(s, [620, 1750, 2600], [180, 260, 400], [1, .8, .35]) * am * hump(n, .25, .7); return fade(norm(x), .01, .1), 0
