#!/usr/bin/env python3
"""How fast does the narration FEEL, and what makes it slow?   (config/approved.json "voice": normal talk 2.5 words/s, target 1.42 x that = about 3.55)
python pace.py --ep ../episodes/NAME                                   report. exit 1 only when the whole video is clearly too slow or too fast
python pace.py --ep ../episodes/NAME --picks picks_X.json --out picks_fast.json   also write quicker picks: first shorter pauses, then a small speed-up, never above tempo_max
A line with "hold": true in script.json keeps its pauses and gets only half of the speed-up (a dramatic beat, but still the same voice). A number does not prove that it sounds good: LISTEN to the first 20 s against a reference video."""
import argparse, json, os, re, numpy as np, soundfile as sf
P = argparse.ArgumentParser(); P.add_argument('--ep', required=True); P.add_argument('--picks'); P.add_argument('--out'); P.add_argument('--json', action='store_true'); A = P.parse_args()
C = json.load(open(os.environ.get('YT_CONFIG') or os.path.dirname(os.path.abspath(__file__)) + '/../../config/approved.json'))['voice']; N0 = C['normal_wps']; goal = N0 * C['pace_factor']
T = json.load(open(A.ep + '/timings.json')); S = {l['id']: l for l in json.load(open(A.ep + '/script.json'))['lines']}; V = A.ep + '/voice/voice.wav'
words = lambda t: len(re.findall(r"[A-Za-z0-9][\w'\u2019]*", re.sub(r'\[[^\]]*\]', '', t))); 
if os.path.exists(V): y, sr = sf.read(V, dtype='float32'); y = y if y.ndim == 1 else y.mean(1); h = sr // 100; e = np.sqrt(np.mean(y[:len(y) // h * h].reshape(-1, h) ** 2, 1)); on = e > np.percentile(e, 95) * .03
else:                                                   # a finished episode without its sound files: the word times are enough
    on = np.zeros(int(T['dur'] * 100) + 2, bool)
    for w in T['words']: on[int(w['start'] * 100):int(w['end'] * 100) + 1] = True
def pauses(a, b):
    q = ~on[int(a * 100):int(b * 100)]; o = []; k = 0
    for v in np.append(q, False):
        if v: k += 1
        else: o += [k / 100] if k >= 12 else []; k = 0
    return o
L = T['lines']; dur = T['dur']; W = sum(words(l['text']) for l in L); R = []
for i, l in enumerate(L):
    d = l['end'] - l['start']; p = pauses(l['start'], l['end']); nx = L[i + 1]['start'] if i + 1 < len(L) else dur; n = words(l['text']); R.append(dict(id=l['id'], n=n, dur=d, wps=n / d, inner=sum(p), long=[round(q, 2) for q in p if q > C['gap_max_s']], after=nx - l['end'], hold=bool(S.get(l['id'], {}).get('hold'))))
sp = sum(r['dur'] - r['inner'] for r in R); inner = sum(r['inner'] for r in R); gaps = dur - sum(r['dur'] for r in R); f = W / dur / N0
save_in = sum(max(0, q - C['gap_max_s']) for r in R if not r['hold'] for q in r['long']); save_gap = sum(max(0, r['after'] - C['pause_max_s']) for r in R[:-1] if not r['hold'])
res = dict(words=W, dur=round(dur, 2), wps=round(W / dur, 2), factor=round(f, 2), talking_wps=round(W / sp, 2), silence_inside=round(inner, 1), silence_between=round(gaps, 1), first_word_s=round(T['words'][0]['start'], 2)); ok = C['pace_min'] <= f <= C['pace_max']
if A.json: print(json.dumps(res | {'ok': ok}))
else:
    print(f"{W} words in {dur:.1f} s = {W/dur:.2f} words/s = {f:.2f} x normal talk (target {C['pace_factor']}, fine from {C['pace_min']} to {C['pace_max']}) -> {'OK' if ok else 'P1 TOO SLOW' if f < C['pace_min'] else 'P1 TOO FAST'}")
    print(f"while talking {W/sp:.2f} words/s; silent {inner:.1f} s inside lines, {gaps:.1f} s between lines; first word at {T['words'][0]['start']:.2f} s")
    print('slowest lines:', ', '.join(f"{r['id']} {r['wps']:.1f}" for r in sorted(R, key=lambda r: r['wps'])[:5]))
    if f < C['pace_min']:
        need = dur - W / goal; print(f"to reach {goal:.1f} words/s the video must lose {need:.1f} s. In this order:"); print(f"  1 cut words the picture already tells  ({goal:.1f} words = 1 s)\n  2 shorten pauses inside lines to {C['gap_max_s']} s: {save_in:.1f} s\n  3 shorten gaps between lines to {C['pause_max_s']} s: {save_gap:.1f} s\n  4 a livelier take of the slowest lines (ask for energy, not for speed)\n  5 speed-up without pitch change, at most x{C['tempo_max']}: up to {(sp+inner)*(1-1/C['tempo_max']):.1f} s")
if A.picks and A.out:
    K = json.load(open(A.picks)); left = max(0, dur - W / goal - save_in - save_gap); t = min(C['tempo_max'], 1 / max(.5, 1 - left / max(1, sp)))
    for r in R:
        k = K.setdefault(r['id'], {'keep': True})
        if r['hold']: k['tempo'] = round(k.get('tempo', 1.) * (1 + (t - 1) / 2), 3); continue
        k['gap_max'] = C['gap_max_s']; k['pause_after_max'] = C['pause_max_s']; k['tempo'] = round(min(C['tempo_max'], k.get('tempo', 1.) * (1 + (t - 1) / 2 if r['n'] < 3 else t)), 3) if not k.get('sound') else 1.      # one or two words: at full speed they get swallowed
    json.dump(K, open(A.out, 'w'), indent=1); print(f"-> {A.out}: pauses to {C['gap_max_s']} s, speed x{t:.2f} on top (cap {C['tempo_max']}). Build it with assemble.py --picks, then listen.")
raise SystemExit(0 if ok else 1)
