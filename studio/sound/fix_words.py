"""python fix_words.py ../episodes/shorter [--dry] [--min-ms 20]
Whisper's word times are rough (it puts words early, or on the breath before them). This measures every word start again with two forced
aligners (align.py) plus the energy onsets of voice.wav, prints the error table and rewrites `words` in timings.json (same format; lines are not touched).
The untouched original is kept as out/<episode>/timings.asr.json. Running it twice is harmless."""
import sys, json, os, re, argparse, hashlib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from dsp import *
from align import spoken, w2v, sphinx
HERE = os.path.dirname(os.path.abspath(__file__)); BIAS = .07      # CTC letters light up ~70 ms after the sound starts (measured against PocketSphinx and energy onsets)
def islands(y):
    """sound islands [(on, off)] in seconds, after closing gaps < 45 ms and dropping blips < 45 ms"""
    e = todb(np.maximum(env_follow(hp(y, 130), .0015, .006), 1e-6)); on = e > np.percentile(e, 95) - 27; z = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0])); I = [list(q) for q in zip(z[::2], z[1::2])]; o = []
    for a, b in I:
        if b - a < 45 and o == [] and len(I) > 1: continue
        if o and a - o[-1][1] < 45: o[-1][1] = b
        else: o.append([a, b])
    return [(a / 1000, b / 1000) for a, b in o if b - a >= 45]
def dips(y):
    """softer landmarks: the level dips by 9 dB or more and comes back (closures of p t k b d g, joins between words) -> times of the way up"""
    e = todb(np.maximum(env_follow(hp(y, 130), .0015, .006), 1e-6)); e = np.convolve(np.pad(e, 4, mode='edge'), np.ones(9) / 9, 'valid'); o = []
    for i in range(20, len(e) - 20):
        if e[i] == e[max(0, i - 40):i + 41].min() and e[max(0, i - 130):i].max() - e[i] > 9 and e[i:i + 90].max() - e[i] > 9: k = i + int(np.argmax(e[i:i + 90] > e[i] + .5 * (e[i:i + 90].max() - e[i]))); o.append(k / 1000) if not o or k / 1000 - o[-1] > .03 else None
    return o
HISS = re.compile(r"^(f|s|th(?!e|is|at|os|ey))"); STOP = re.compile(r'^[ptkcgbd]')
def line_words(y, words, asr):
    """asr = the old start times (third opinion). -> [(start, end, method)] relative to the line's audio"""
    x = resample_poly(y, 1, 3).astype(np.float32); tk = [spoken(w) for w in words]
    if not any(re.search('[aeiouy]', q) for q in tk): return [(asr[i], asr[i + 1] if i + 1 < len(asr) else len(y) / SR, 'sound') for i in range(len(asr))], [a for a, _ in islands(y)]      # "Shhh": nothing to align
    A = w2v(x, tk); B = sphinx(x, tk); I = islands(y); D = len(y) / SR; ons = [a for a, _ in I]; soft = dips(y); est = []; R = []; big = [q[0] for o, q in zip(I, I[1:]) if q[0] - o[1] > .12]      # big = sound after a real pause: a new phrase starts there
    near = lambda t: min((abs(t - a) for a in ons + soft), default=9)
    for i in range(len(words)):
        a = A[i][0] - BIAS if A[i] else None; b = B[i][0] if B else None; a = b if a is None else a; a = asr[i] if a is None else a; b = a if b is None else b; agree = abs(a - b) <= .09
        if agree: t, how = (a + b) / 2, 'both'
        else:                                                                      # aligners disagree: believe the one near a real sound onset and near the third opinion
            c = lambda t: min(near(t), .12) + .3 * abs(t - asr[i] - BIAS) - .15 * any(abs(t - p) < .1 for p in big); t, how = (a, 'ctc') if c(a) < c(b) + .03 else (b, 'phones'); m = [q for q in soft if min(a, b) + .03 < q < max(a, b) and abs(q - t) < .16]
            if not m and min(near(a), near(b)) > .04 and abs(a - b) < .2: t = (a + b) / 2; how = 'mean'      # nothing to hold on to: split the difference
            if m and near(t) > .06: t = min(m, key=lambda q: abs(q - asr[i] - BIAS))
        est.append([max(0, t), how, agree])
    for i, (t, how, agree) in enumerate(est):
        lo = est[i - 1][0] + .05 if i else -1; hiss = HISS.match(tk[i]); g = [a for a in ons if -.13 <= a - t <= (.05 if hiss else .13) and a > lo]; f = [a for a in soft if -.04 <= a - t <= .11 and a > lo] if STOP.match(tk[i]) else []
        if g: t = min(g, key=lambda a: abs(a - t)); how += '+onset'
        elif f: t = min(f, key=lambda a: abs(a - t)); how += '+burst'
        if not any(a - .01 <= t <= b for a, b in I) and not (hiss and agree):       # a word cannot start in silence: move to the next sound (quiet f/s excepted)
            n = [a for a in ons if 0 < a - t < .45]; t, how = (n[0], how + '+next') if n else (t, how)
        est[i][:2] = [t, how]
    for i in range(1, len(est)): est[i][0] = max(est[i][0], est[i - 1][0] + .05)
    for i, (t, how, _) in enumerate(est):
        z = est[i + 1][0] if i + 1 < len(est) else D; off = [b for a, b in I if t + .03 < b < z]; off = [b for b in off if not any(b < a < z - .02 for a, _ in I)] or off[-1:]
        R.append((float(t), float(min(z, off[0] if off else z)), how))
    return R, ons
def main(a):
    polite(1100); tf = f'{a.ep}/timings.json'; T_ = json.load(open(tf, encoding='utf8')); vf = f'{a.ep}/voice/voice.wav'; x, sr = sf.read(vf); assert sr == SR; h = hashlib.md5(open(vf, 'rb').read()).hexdigest()[:12]; od = f'{HERE}/out/{os.path.basename(os.path.abspath(a.ep))}'; os.makedirs(od, exist_ok=True)
    if a.redo and T_.get('words_fixed') == h: T_ = json.load(open(f'{od}/timings.asr.json', encoding='utf8'))
    if T_.get('words_fixed') == h and not a.dry: print('words already fixed for this voice'); return
    if not T_.get('words_fixed') and not a.dry: json.dump(T_, open(f'{od}/timings.asr.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    out = []; err = []; hard = []; tab = []
    for l in T_['lines']:
        W = [w for w in T_['words'] if w['line'] == l['id']]; R, ons = line_words(x[N(l['start']):N(l['end'])], [w['w'] for w in W], [w['start'] - l['start'] for w in W]); l0 = l['start']; tab.append(f"{l['id']}: " + ' '.join(f"{w['w']}{(r[0] + l0 - w['start']) * 1000:+.0f}" for w, r in zip(W, R)))
        for w, r in zip(W, R):
            s = round(l0 + r[0], 3); d = (w['start'] - s) * 1000; err.append(d); hard += [d] if 'onset' in r[2] and r[0] > .02 else []
            out.append(dict(w, start=s, end=round(l0 + r[1], 3)) if abs(d) >= a.min_ms else dict(w, end=round(max(w['start'] + .04, l0 + r[1]), 3)))
        l['_lead'] = R[0][0]
    for w, z in zip(out, out[1:]): w['end'] = max(w['start'] + .03, min(w['end'], z['start']))              # no overlaps
    for w in out: w['end'] = round(w['end'], 3)
    P = lambda n, d: print(f'{n}: n={len(d)}  median {np.median(d):+.0f} ms  |error| median {np.median(np.abs(d)):.0f}, p90 {np.percentile(np.abs(d), 90):.0f}, max {np.abs(d).max():.0f} ms;  over 60 ms: {(np.abs(d) > 60).sum()} ({(np.abs(d) > 60).mean() * 100:.0f} %)')
    print('old word start minus measured start (- = caption too early)'); P('all words      ', np.array(err)); P('after a silence', np.array(hard or [0])); print('\n'.join(tab))
    late = [f"{l['id']} {l['_lead'] * 1000:.0f} ms" for l in T_['lines'] if l['_lead'] > .15]; print('lines that begin with a breath/pause, so the first WORD comes later than the line start (use L..w0 for hits):', ', '.join(late) or 'none'); [l.pop('_lead') for l in T_['lines']]
    if a.dry: return
    T_['words'] = out; T_['words_fixed'] = h; json.dump(T_, open(tf + '.tmp', 'w', encoding='utf8'), indent=1, ensure_ascii=False); os.replace(tf + '.tmp', tf); print(f'wrote {tf}')
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('ep'); p.add_argument('--dry', action='store_true'); p.add_argument('--redo', action='store_true', help='start again from the untouched ASR times'); p.add_argument('--min-ms', type=float, default=20); main(p.parse_args())
