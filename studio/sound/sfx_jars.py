"""Sounds of "Forty Jars": the hummed tune (up, up, down), jars, lamps, the tower bell, coats, breaking glass. Pure synthesis, all original.
Loaded at the end of sfx.py. Every function returns (audio, hit_seconds) like the ones there. The tune is D, F sharp, E: it stops one step above home on purpose."""
from sfx import *
from sfx_alp import bell, MID

def humv(r, k, d, k0=None, glide=.07, vib=.22, breath=.05, child=1.0):
    """one closed-mouth hum: weak upper harmonics, nose resonances, vibrato that arrives late. k0 = where the pitch comes from"""
    n = N(d); t = T(n); kk = k + ((k0 - k) * np.exp(-t / glide) if k0 is not None else 0) + vib * np.sin(2 * np.pi * 5.6 * t + r.uniform(0, 6)) * np.clip((t - .10) / .2, 0, 1) + .05 * smooth_noise(r, n, 9)
    f = MID(kk); x = sum(a * osc(f * h, r.uniform(0, 6)) for h, a in enumerate([1, .55, .30, .13, .07, .04, .02], 1)); x = x + .9 * bp(x, 230 * child, 420 * child) + .5 * bp(x, 900 * child, 1500 * child)
    x = x + breath * 8 * tvbp(noise(r, n), f * 2, 4) / 4; return norm(x * np.minimum(1, t / .035) * np.clip((d - t) / (d * .45), 0, 1) ** 1.2)
def glassy(k, d, r=None): f = float(MID(k)); return modal([f, f * 2.001, f * 3.01, f * 5.4], [1, .28, .12, .06], [d * .5, d * .3, d * .18, d * .06], d)
HALL = room_ir(1.5, .02, 6000, seed=61, size=2.0)
def wet(x, k=.28, ir=HALL): return stereo(x) + k * convolve(stereo(x), ir)[:len(x)]
def note1(r, k, k0, d=1.0):
    x = buf(d + .5); place(x, humv(r, k, d * .62, k0), 0, .9); place(x, glassy(k + 12, d + .3), 0, .30); place(x, m(note('celesta', k + 12, d, 70)), 0, .5); return fade(wet(x), .001, .2)
@cue('hum_up')
def hum_up(r, v, dur): return note1(r, 74, 69), .02
@cue('hum_up2')
def hum_up2(r, v, dur): return note1(r, 78, 74), .02
@cue('hum_down')
def hum_down(r, v, dur): return note1(r, 76, 78, 1.3), .02
@cue('hum_posy')
def hum_posy(r, v, dur):
    x = buf(2.0)
    for t, k, k0, d in ((0, 74, 71, .42), (.36, 78, 74, .42), (.72, 76, 78, .95)): place(x, humv(r, k, d, k0, breath=.09, child=1.15), t, .9)
    return fade(wet(x, .16), .001, .2), .02
CH39 = [50, 57, 62, 66, 69, 74, 76, 78, 81, 62, 69, 74, 86]
@cue('choir_hum')
def choir_hum(r, v, dur):
    d = dur or 2.8; x = buf(d, 1)
    for i, k in enumerate(CH39): place(x, pan(humv(r, k + r.uniform(-.06, .06), d * r.uniform(.8, .98), k - 2, .10, .18, .04, .9), r.uniform(-.8, .8)), r.uniform(0, .12), .32)
    e = np.minimum(1, T(len(x)) / .30)[:, None]; return fade(norm(x * e + .4 * convolve(x * e, HALL)[:len(x)]), .01, .5), .10
@cue('towerbell')
def towerbell(r, v, dur):
    d = 5.0; x = buf(d, 1); place(x, stereo(bell(MID(50), d, 1.3, r, .06)), 0, 1); place(x, pan(bell(MID(57), 3.0, .4, r, .05), .2), 0, .28); place(x, stereo(sat(low_thump(150, 73, 1.2, .3, .04), 2)), 0, .55)
    return fade(x + .35 * convolve(x, room_ir(2.6, .05, 3600, seed=62, size=3))[:len(x)], .0004, 1.6), 0
@cue('bell_creak')
def bell_creak(r, v, dur):
    d = [.9, 1.1, .8][v]; n = N(d); t = T(n); rate = 34 + 26 * np.sin(np.pi * t / d) + 5 * smooth_noise(r, n, 8); ph = np.cumsum(rate) / SR; g = np.diff(np.floor(ph), prepend=0) * r.uniform(.6, 1, n)
    x = sum(a * bp(g, f * .94, f * 1.06) for f, a in ((420, 1), (780, .8), (1340, .5))); return fade(stereo(norm(x) * hump(n, .4, 1.0)), .01, .15), .1
@cue('jar_clink')
def jar_clink(r, v, dur):
    d = .7; f = [2050, 2320, 1880][v]; x = modal(f * np.array([1, 1.62, 2.38, 3.1, 4.4]), [1, .7, .5, .35, .2], [.16, .10, .07, .05, .03], d); place(x, wood(r, 520, .12, .4), .004, .5); place(x, bp(noise(r, N(.01)), 3000, 9000) * exp_env(N(.01), .0002, .002), 0, .8)
    return fade(wet(x, .12), .0003, .2), 0
@cue('lamp_blink')
def lamp_blink(r, v, dur):
    k = [86, 90, 93][v]; x = buf(.7); place(x, glassy(k, .6), 0, .8); place(x, glassy(k + 7, .4), .03, .3); n = N(.16); place(x, bp(noise(r, n), 500, 2600) * hump(n, .3, 2), 0, .25); return fade(wet(x, .25), .0005, .2), 0
@cue('lamps_off')
def lamps_off(r, v, dur):
    d = 1.9; x = buf(d, 1); n = N(1.1); t = T(n); y = osc(46 + 330 * np.exp(-t / .16)) * exp_env(n, .002, .34); place(x, stereo(sat(y, 2.2)), 0, .9); place(x, stereo(low_thump(170, 44, .9, .26, .05)), 0, .8)
    for i in range(8): q = N(.18); place(x, pan(bp(noise(r, q), 300, 2400) * exp_env(q, .003, .035) + .4 * glassy(80 - 3 * i, .18)[:q], (-1) ** i * .7), i * .012, .45)
    return fade(x + .3 * convolve(x, HALL)[:len(x)], .0005, .5), 0
@cue('light_crawl')
def light_crawl(r, v, dur):
    d = 1.7; x = buf(d, 1); K = [86, 90, 88, 93, 90, 95, 93, 98, 95, 100, 98, 102]
    for i, k in enumerate(K): place(x, pan(glassy(k, .28), -.5 + i * .06), .02 + i * .105 + r.uniform(-.015, .015), .5)
    for i in range(9): n = N(.05); place(x, pan(bp(noise(r, n), 900, 4200) * hump(n, .4, 2), -.3 + i * .05), .30 + i * .10, .20)
    return fade(x + .2 * convolve(x, HALL)[:len(x)], .002, .3), .02
@cue('light_fly')
def light_fly(r, v, dur):
    d = 1.3; n = N(d); u = np.linspace(0, 1, n); a = tvbp(noise(r, n), 700 + 3600 * hump(n, .4, 1.2), 1.6) * hump(n, .35, 1.8); x = pan(norm(a) * .5, 0)
    for i, k in enumerate([74, 78, 81, 86, 90, 93, 98]): place(x, pan(glassy(k, .7), -.5 + i * .17), .04 + i * .055, .30)
    return fade(x + .25 * convolve(x, HALL)[:len(x)], .004, .3), .30
@cue('wall_through')
def wall_through(r, v, dur):
    d = 1.6; n = N(d); t = T(n); u = t / d; w = tvbp(noise(r, n), 160 + 900 * np.exp(-((u - .28) / .2) ** 2), 2.2) * hump(n, .28, 1.5); g = osc(58 + 26 * np.sin(2 * np.pi * 7 * t) * np.exp(-t * 2)) * hump(n, .2, 1.4)
    rub = lp(noise(r, n), 700) * (np.abs(smooth_noise(r, n, 60)) ** 2) * hump(n, .35, 2); x = norm(w) * .7 + sat(g, 2.5) * .8 + norm(rub) * .5; y = buf(d, 1); place(y, stereo(x), 0, 1); place(y, pan(humv(r, 49, 1.1, 44, .2, .5, .1, .7), -.3), .1, .30); place(y, pan(humv(r, 50, 1.1, 45, .2, .5, .1, .7), .3), .1, .30)
    return fade(y + .3 * convolve(y, HALL)[:len(y)], .004, .4), .12
@cue('land_roof')
def land_roof(r, v, dur):
    d = 1.1; x = buf(d, 1); place(x, stereo(sat(low_thump(140, 52, .5, .10, .02), 2.4)), 0, 1)
    for i in range(9): t0 = .004 if i < 2 else r.uniform(.04, .55); place(x, pan(modal(r.uniform(700, 1500) * np.array([1, 1.7, 2.9]), [1, .6, .3], [.03, .02, .01], .14) + bp(noise(r, N(.14)), 1200, 5000) * exp_env(N(.14), .0004, .006), r.uniform(-.6, .6)), t0, .55 * np.exp(-t0 * 2.6))
    return fade(x + .15 * convolve(x, HALL)[:len(x)], .0004, .3), 0
@cue('coat_flap')
def coat_flap(r, v, dur):
    d = .8; x = buf(d)
    for i in range(6): n = N(.13); place(x, lp(noise(r, n), 1500 - 120 * i) * hump(n, .25, 2.2), .02 + i * .105 * r.uniform(.85, 1.1), 1 - .1 * i)
    return fade(stereo(x), .003, .15), .05
@cue('gold_bloom')
def gold_bloom(r, v, dur):
    d = 3.4; x = buf(d, 1)
    for i, k in enumerate([38, 50, 57, 62, 66, 69, 74, 78, 81, 86]): place(x, pan(m(note('harp', k, 2.6, 84)), -.5 + i * .11), i * .075, .8)
    for i, k in enumerate([62, 66, 69, 74]): place(x, pan(humv(r, k, 2.6, k - 5, .25, .2, .05), -.6 + i * .4), .1, .20)
    n = N(1.8); place(x, stereo(norm(hp(noise(r, n), 5000)) * hump(n, .45, 1.6)), 0, .06); return fade(x + .35 * convolve(x, HALL)[:len(x)], .001, .8), 0
def shard(r, f, d=.25): return modal(f * np.array([1, 1.53, 2.41, 3.3]), [1, .7, .5, .3], np.array([.10, .07, .05, .03]) * d / .25, d)
@cue('glass_crack')
def glass_crack(r, v, dur):
    x = buf(1.0, 1); n = N(.05); place(x, stereo(hp(noise(r, n), 1400) * exp_env(n, .0002, .008)), 0, 1.1); place(x, stereo(shard(r, 1900, .5)), 0, .7)
    for i in range(12): t0 = .03 + r.exponential(.14); place(x, pan(shard(r, r.uniform(2400, 5200), .16), r.uniform(-.6, .6)), min(t0, .7), .34 * np.exp(-t0 * 2))
    return fade(x + .25 * convolve(x, HALL)[:len(x)], .0003, .25), 0
@cue('glass_burst')
def glass_burst(r, v, dur):
    d = 3.2; x = buf(d, 1); n = N(.7); place(x, stereo(hp(noise(r, n), 700) * exp_env(n, .0006, .11)), 0, 1.0); place(x, stereo(sat(low_thump(170, 42, 1.4, .34, .05), 2.2)), 0, .95)
    for i in range(90): t0 = r.exponential(.42); place(x, pan(shard(r, r.uniform(1500, 6500), r.uniform(.15, .5)), r.uniform(-.9, .9)), min(t0, 2.5), .30 * np.exp(-t0 * .9))
    for i, k in enumerate([74, 78, 81, 86, 90, 93, 98, 102]): place(x, pan(glassy(k, 1.4), -.7 + i * .2), .10 + i * .05, .26)
    return fade(x + .3 * convolve(x, HALL)[:len(x)], .0004, .9), 0
@amb('nightlane')
def a_nightlane(r, d):
    n = N(d); w = np.stack([norm(bp(noise(r, n), 140, 700, 1) * (.6 + .4 * smooth_noise(r, n, .4))) for _ in range(2)], 1) * .6; t = T(n)
    for c, f in ((0, 4180), (1, 4420)): w[:, c] += .10 * np.sin(2 * np.pi * f * t) * (np.sin(2 * np.pi * 17 * t) > .2) * (np.sin(2 * np.pi * (.62 + .07 * c) * t) > .1)
    return w
@amb('morning')
def a_morning(r, d):
    n = N(d); x = np.stack([norm(bp(noise(r, n), 200, 1600, 1) * (.6 + .4 * smooth_noise(r, n, .5))) for _ in range(2)], 1) * .35
    for i in range(int(d * 1.3)):
        q = N(r.uniform(.06, .14)); u = np.linspace(0, 1, q); f0 = r.uniform(2600, 4600); c = osc(f0 * (1 + .25 * np.sin(np.pi * u) * r.choice([-1, 1]))) * hump(q, .4, 1.5); p = r.uniform(-.8, .8); t0 = r.uniform(0, max(.1, d - 1))
        for j in range(r.integers(1, 4)): place(x, pan(c, p), t0 + j * .17, r.uniform(.10, .3))
    return x
