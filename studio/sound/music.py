"""Original score, rendered from single notes (bank.py). Sections stretch their tempo a little so that bar lines land on script anchors.
Motif: a falling line ("every lie makes you shorter"). The payoff plays the same line upside down, rising.
A sheet looks like {"sections":[{"style","from","to","bpm","gain","key"}], "stops":[{"at","dur"}], "stabs":[{"at","chord","kind"}]} (all times are ANCHORs)."""
import sys, json, numpy as np
from dsp import *
from bank import note
PAN = dict(marimba=.35, xylo=.4, pizz=-.15, contrabass=.05, bassoon=-.4, clarinet=.3, flute=.25, uke=-.45, celesta=.5, glock=.55, piano=-.1, strings=0, spicc=0, trem=0, harp=-.5, horns=.2, choir=0, timp=.1, taiko=0, woodblock=-.55, temple=.6, kit=0, brush=.2, revcym=0, orchkit=0)
SEND = dict(marimba=.18, pizz=.22, contrabass=.08, bassoon=.2, clarinet=.25, flute=.25, uke=.12, celesta=.35, glock=.4, piano=.3, strings=.4, spicc=.25, trem=.4, harp=.35, horns=.4, choir=.5, timp=.25, taiko=.25, woodblock=.2, temple=.2, brush=.1, kit=.1, orchkit=.3)
GAIN = dict(marimba=.55, xylo=.35, pizz=.62, contrabass=.95, bassoon=.42, clarinet=.33, flute=.28, uke=.4, celesta=.3, glock=.16, piano=.62, strings=.46, spicc=.5, trem=.38, harp=.42, horns=.36, choir=.3, timp=.55, taiko=.6, woodblock=.22, temple=.2, brush=.3, kit=.25, orchkit=.35, xx=1)
CH = {'C': [0, 4, 7], 'A7': [9, 13, 16, 7], 'D7': [2, 6, 9, 12], 'G7': [7, 11, 14, 5], 'F': [5, 9, 12], 'Dm7': [2, 5, 9, 12], 'Am': [9, 12, 16], 'Em': [4, 7, 11], 'Cm': [0, 3, 7], 'Ab': [8, 12, 15], 'Fm': [5, 8, 12], 'G': [7, 11, 14], 'Edim': [1, 4, 7, 10], 'C6': [0, 4, 7, 9]}
# melody per bar: (beat, midi, beats). Every four bars the line sinks about an octave.
MEL = [[(0, 76, .4), (.5, 75, .4), (1, 76, .4), (1.5, 79, .5), (2.5, 72, .5)], [(0, 73, .4), (.5, 74, .4), (1, 73, .4), (1.5, 69, .5), (2.5, 64, .5), (3.5, 69, .4)],
       [(0, 72, .4), (.5, 71, .4), (1, 72, .4), (1.5, 66, .5), (2.5, 69, .5), (3, 66, .5)], [(0, 65, .4), (.5, 64, .4), (1, 62, .4), (1.5, 59, .4), (2, 55, .8), (3, 59, .4), (3.5, 62, .4)]]
PROG = ['C', 'A7', 'D7', 'G7']

def swing(b, s=.09): f = b % 1; return b + (s if abs(f - .5) < .01 else 0)
def comedy(bars, r, o):
    """tiptoe comedy: bass on 1 and 3, pizzicato answers, marimba tells the joke, bassoon replies"""
    E = []; k = o.get('key', 0); busy = o.get('busy', 1.0)
    for b in range(bars):
        c = PROG[b % 4]; n = CH[c]; B = b * 4; root = 36 + (n[0] + k) % 12; fifth = root + (7 if root + 7 < 50 else -5)
        E += [(B, 'contrabass', root, .8, 96), (B + 2, 'contrabass', fifth, .8, 84)]
        if b % 4 == 3: E.append((B + 3.5, 'contrabass', root + 4 if root + 4 < 54 else root, .4, 80))
        for q in (1, 3):
            for m in n[:3]: E.append((B + q, 'pizz', 60 + (m + k) % 12, .3, 62 + 6 * (q == 1)))
        E += [(B + 1, 'brush', 38, .3, 52), (B + 3, 'brush', 38, .3, 58)] + [(swing(B + q), 'woodblock', 76, .1, 34 + 12 * (q % 2 == 1)) for q in (.5, 1.5, 2.5, 3.5)] * (busy > .8)
        phrase = b // 4 % 2
        for q, m, d in MEL[b % 4]:
            if phrase == 0: E.append((swing(B + q), 'marimba', m + k, d, 88 if q == 0 else 74)); 
            else: E.append((swing(B + q), 'bassoon', m + k - 24, d, 78)); E.append((swing(B + q), 'marimba', m + k, d, 52)) if q % 1 == 0 else None
        if b % 4 == 3 and phrase == 1: E += [(B + 2 + .25 * i, 'clarinet', 79 + k - i, .22, 66) for i in range(6)]
    return E
def sneak(bars, r, o):
    E = []; k = o.get('key', 0)
    for b in range(bars):
        B = b * 4; L = [48, 47, 46, 45, 44, 43, 43, 47]
        for i in range(4): E.append((B + i, 'contrabass', L[(b * 4 + i) % 8] + k - 12 + 0, .5, 82 - 8 * (i % 2))); E.append((B + i + .5, 'pizz', L[(b * 4 + i) % 8] + k + 15, .2, 50))
        E += [(swing(B + 1.5), 'bassoon', 55 + k, .3, 70), (B + 2, 'bassoon', 54 + k, .3, 66), (swing(B + 2.5), 'bassoon', 55 + k, .6, 74)]
    return E
def tension(bars, r, o):
    """nervous pulse. level 1..3 = how much is playing; grows inside the section"""
    E = []; lv = o.get('level', 1); k = o.get('key', 0); chords = ['Cm', 'Ab', 'Fm', 'G']
    for b in range(bars):
        B = b * 4; c = CH[chords[b % 4]]; root = 36 + (c[0] + k) % 12; u = b / max(1, bars - 1); g = .75 + .25 * u
        for i in range(8): E.append((B + i / 2, 'contrabass', root + (12 if i in (3, 6) else 0), .3, (88 if i % 4 == 0 else 62) * g))
        for i in range(8): E.append((B + i / 2, 'woodblock', 72 if i % 2 else 77, .1, 40 * g))
        for m in c: E.append((B, 'trem', 60 + (m + k) % 12, 4.02, 42 + 24 * u + 6 * lv))
        E.append((B, 'trem', 72 + k + b % 4, 4.02, 38 + 22 * u + 5 * lv))                                   # chromatic climb on top
        if lv >= 2:
            for i in range(8): E.append((B + i / 2 + .0, 'spicc', 60 + (c[[0, 1, 2, 1][i % 4]] + k) % 12, .2, (72 if i % 4 == 0 else 52) * g))
            E += [(B, 'taiko', 48, .5, 70 * g), (B + 2.5, 'taiko', 48, .5, 50 * g)]
        if lv >= 3: E += [(B, 'timp', 36 + (c[0] + k) % 12 + (12 if (c[0] + k) % 12 < 1 else 0), .5, 90 * g), (B + 3, 'taiko', 55, .3, 62 * g), (B + 3.5, 'taiko', 55, .3, 74 * g), (B, 'horns', 48 + (c[0] + k) % 12, 1.2, 74 * g), (B + 2, 'horns', 48 + (c[1] + k) % 12, 1.4, 70 * g)]
    return E
def heist(bars, r, o):
    """the flaw becomes a tool: the comedy tune, faster, a step higher every bar"""
    E = []
    for b in range(bars):
        B = b * 4; k = o.get('key', 0) + 2 * b; n = CH['C']; root = 36 + k % 12
        E += [(B + i, 'contrabass', root + [0, 7, 12, 7][i], .4, 92 if i % 2 == 0 else 76) for i in range(4)] + [(B + i + .5, 'pizz', 60 + (m + k) % 12, .2, 68) for i in range(4) for m in n] + [(B + i / 2, 'brush', 38 if i % 2 else 40, .2, 44 + 18 * (i % 4 == 2)) for i in range(8)]
        for q, m, d in MEL[0]: E += [(B + q, 'marimba', m + k, d, 92), (B + q, 'spicc', m + k - 12, .3, 70), (B + q, 'clarinet', m + k, d, 62)]
        E += [(B + 3 + .25 * i, 'pizz', 67 + k + [0, 2, 4, 5][i], .15, 74) for i in range(4)] + [(B, 'taiko', 48, .4, 62)]
    return E
def fall(bars, r, o):
    """midpoint turn: the tune collapses, one falling line in low strings"""
    E = []; T4 = bars * 4
    for i, m in enumerate([63, 62, 60, 59, 55, 54, 53, 48][:max(4, T4)]): E += [(i * T4 / 8, 'strings', m, T4 / 8 + .3, 74 - 4 * i), (i * T4 / 8, 'piano', m + 12, 1, 60 - 3 * i)]
    return E + [(0, 'strings', 48, T4, 60), (0, 'contrabass', 36, 1, 80)]
def tender(bars, r, o):
    """almost nothing: single piano notes with air between them, one held string"""
    E = []; L = [(0, 67), (1.5, 72), (4, 71), (5.5, 67), (8, 64), (10, 67), (12, 62), (14, 60)]
    for q, m in L:
        if q < bars * 4 - .5: E.append((q, 'piano', m + o.get('key', 0), 3.5, 48)); 
    return E + [(0, 'strings', 60, bars * 4, 30), (0, 'strings', 67, bars * 4, 24)]
def payoff(bars, r, o):
    """the motif turned upside down: it climbs. Piano + strings, horns and glockenspiel join after the first bars"""
    E = []; pr = ['F', 'G', 'Em', 'Am', 'Dm7', 'G', 'C', 'C6']; up = [[(0, 69, 1.5), (1.5, 72, .5), (2, 77, 2)], [(0, 71, 1.5), (1.5, 74, .5), (2, 79, 2)], [(0, 76, 1), (1, 79, 1), (2, 83, 2)], [(0, 84, 3), (3, 83, .5), (3.5, 81, .5)], [(0, 81, 1.5), (1.5, 77, .5), (2, 74, 2)], [(0, 79, 1.5), (1.5, 83, .5), (2, 86, 2)], [(0, 84, 4)], [(0, 88, 2), (2, 84, 2)]]
    if bars < 7: pr, up = (pr[:bars - 1] + ['C'])[-bars:], up[:bars - 1] + [up[6]]
    for b in range(bars):
        c = CH[pr[b % 8]]; B = b * 4; root = 36 + c[0] % 12; u = min(1, b / 2); arp = [root + 12, 48 + c[2] % 12 + (12 if c[2] % 12 < c[0] % 12 else 0), 60 + c[1] % 12, 60 + c[2] % 12]
        E += [(B + i / 2, 'piano', arp[[0, 1, 2, 3, 2, 3, 2, 1][i]], 1.2, 58 + 8 * (i == 0) + 8 * u) for i in range(8)] + [(B, 'contrabass', root, 2, 84), (B, 'strings', root + 12, 4.1, 72)]
        for m in c[:3]: E.append((B, 'strings', 60 + m % 12, 4.1, 58 + 12 * u))
        for q, m, d in up[b % 8]: E += [(B + q, 'strings', m, d + .1, 76 + 10 * u), (B + q, 'piano', m, d, 78)] + ([(B + q, 'glock', m + 12, 1, 58)] if q == 0 else [])
        if b >= 1: E += [(B, 'horns', 48 + c[0] % 12, 4, 58 + 10 * u), (B, 'horns', 48 + c[2] % 12, 4, 54 + 8 * u), (B, 'timp', 36 + c[0] % 12, 1, 60)]
    return E
def button(bars, r, o):
    """end tag: comedy, then a dominant pickup whose answer is the very first downbeat of the video"""
    E = [e for e in comedy(bars, r, {**o, 'busy': .5}) if e[0] < bars * 4 - 2]; Z = o.get('beats', bars * 4); E = [e for e in E if e[0] < Z - 2]
    return E + [(Z - 2 + .5 * i, 'pizz', m, .2, 78 + 6 * i) for i, m in enumerate([67, 65, 62])] + [(Z - 2 + .5 * i, 'bassoon', m - 12, .25, 74) for i, m in enumerate([55, 53, 50])] + [(Z - .5, 'contrabass', 43, .3, 96), (Z - .5, 'pizz', 59, .2, 88), (Z - .5, 'pizz', 65, .2, 84), (Z - .5, 'woodblock', 77, .1, 60)]
def silence(bars, r, o): return []
def score(bars, r, o):
    """hand-written notes from the sheet: "notes": [[beat, instrument, midi, beats, velocity], ...]"""
    return [tuple(e) for e in o['notes']]
STY = dict(comedy=comedy, sneak=sneak, tension=tension, heist=heist, fall=fall, tender=tender, payoff=payoff, button=button, silence=silence, score=score)
BPM = dict(comedy=126, sneak=104, tension=132, heist=144, fall=80, tender=66, payoff=96, button=126, silence=60, score=90)
STAB = {'one_low': [('piano', 41, 3.2, 62)], 'one_high': [('piano', 72, 3, 46)], 'ta_da': [('spicc', q, .3, 95) for q in (48, 55, 64, 72)] + [('horns', 60, .5, 80), ('timp', 48, None, 90)], 'sting': [('spicc', q, .16, 98) for q in (48, 54, 60, 63)] + [('timp', 48, None, 95), ('piano', 36, 1.2, 100)], 'plink': [('pizz', q, .2, 92) for q in (60, 66, 72)] + [('woodblock', 76, .1, 90)],
        'low': [('piano', 33, 3, 82), ('strings', 45, 2.4, 52), ('contrabass', 33, 1.5, 90)], 'swell': [('strings', q, 2.2, 66) for q in (53, 60, 65, 69)] + [('harp', 65, 1, 80), ('harp', 72, 1, 75)]}
def auto_sheet(ep):
    """no hand-made sheet: build one from the `beat` tags"""
    M = dict(hook='comedy', rule='comedy', joke='comedy', hero='sneak', plant=None, crisis='tension', turn=None, payoff='payoff', loop='button'); S = []
    for l in ep.lines:
        st = M.get(ep.meta.get(l['id'], {}).get('beat')); st = st or (S[-1]['style'] if S else 'comedy')
        if ep.meta.get(l['id'], {}).get('emotion') in ('whisper', 'sad') and st == 'tension': st = 'tender'
        if not S or S[-1]['style'] != st: S.append(dict(style=st, **{'from': l['id']}))
    for i, s in enumerate(S): s['to'] = S[i + 1]['from'] if i + 1 < len(S) else 'end'
    S[0]['from'] = 0; return dict(sections=S, stops=[], stabs=[])
def render(sheet, ep, total=None):
    """-> (stereo audio, log of the resolved sections/hits)"""
    D = total or ep.dur; n = N(D + 3); dry = np.zeros((n, 2), np.float32); wet = np.zeros((n, 2), np.float32); r = np.random.default_rng(7); log = []; stops = [(ep.at(s['at']), s.get('dur', .5)) for s in sheet.get('stops', [])]
    stops = [(a, (ep.at(s['until']) - a) if 'until' in s else d) for (a, d), s in zip(stops, sheet.get('stops', []))]
    for s in sheet['sections']:
        a, z = ep.at(s['from']), min(ep.at(s['to']), D); st = s['style']
        if z - a < .3 or st == 'silence': log.append(dict(style=st, t0=round(a, 3), t1=round(z, 3))); continue
        bpm = s.get('bpm', BPM[st]); beats = max(2, 2 * round((z - a) / (120 / bpm))); bars = -(-beats // 4); unit = (z - a) / beats; E = [e for e in STY[st](bars, r, {**s, 'beats': beats}) if e[0] < beats - .01]; g0 = db(s.get('gain', 0)); o0 = N(a) - 480; o0 = max(0, o0); q0 = o0 / SR; m_ = min(n, N(z + 1)) - o0; G = np.zeros((m_, 2), np.float32); W = np.zeros((m_, 2), np.float32)
        for q, ins, mi, d, v in E:
            t = a + q * unit
            if t >= z - .02 or any(x - .03 <= t < x + y - .02 for x, y in stops): continue
            t += 0 if q % 4 == 0 else r.normal(0, .003); v = np.clip(v * r.uniform(.94, 1.05), 5, 120); held = z - t + .05 if d is None else min(d * unit, z - t + .05); nx = [x for x, _ in stops if x > t]
            y = note(ins, mi, held, v, rel=.28 if ins in ('strings', 'horns', 'choir', 'trem', 'piano') else .09); y = pan(y[:, 0] if y.shape[1] == 1 else y.mean(1), PAN[ins]) if y.shape[1] == 1 else y * np.array([1 - max(0, PAN[ins]) * .6, 1 + min(0, PAN[ins]) * .6]); y = y * GAIN[ins] * g0
            place(G, y, t - q0); place(W, y, t - q0, SEND.get(ins, .2))
        if s.get('fade_in'): k = N(s['fade_in']); h = N(a) - o0 + k; G[:h] *= np.interp(np.arange(h), [h - k, h], [0, 1])[:, None]
        if s.get('swell'): e = np.interp(np.arange(m_) + o0, [N(a), N(z)], [db(s['swell']), 1])[:, None]; G *= e; W *= e
        c = np.interp(np.arange(m_) + o0, [N(z), N(z + (.10 if s.get('cut', True) else .8))], [1, 0])[:, None]; dry[o0:o0 + m_] += G * c; wet[o0:o0 + m_] += W * c      # sections do not smear into each other
        log.append(dict(style=st, t0=round(a, 3), t1=round(z, 3), beats=beats, bpm=round(60 / unit, 1)))
    e = np.ones(n, np.float32)
    for a, d in stops: i, j = N(a), N(a + d); e[max(0, i - N(.012)):i] *= np.linspace(1, 0, len(e[max(0, i - N(.012)):i])); e[i:max(i, j - N(.01))] = 0
    dry *= e[:, None]; wet *= e[:, None]
    for s in sheet.get('stabs', []):
        t = ep.at(s['at'])
        for ins, mi, d, v in s.get('notes') or STAB[s['kind']]: y = note(ins, mi + s.get('key', 0), d, v); y = stereo(y[:, 0] if y.shape[1] == 1 else y); y = y * GAIN[ins] * db(s.get('gain', 0)); place(dry, y, t); place(wet, y, t, .3)
        log.append(dict(stab=s['kind'], t0=round(t, 3)))
    w = convolve(wet, room_ir(1.5, .02, 5200, er=8, seed=31, size=2.2))[:n]; x = hp(dry + .55 * w, 38).astype(np.float32); del dry, wet, w; i = N(D); tail = x[i:i + N(1.2)] * np.linspace(1, 0, N(1.2))[:, None]; x = x[:i]
    return x, tail, log
if __name__ == '__main__':
    import soundfile as sf
    from timeline import Episode
    ep = Episode(sys.argv[1]); sh = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else auto_sheet(ep); x, tail, log = render(sh.get('music', sh), ep)
    sf.write('/tmp/music.wav', norm(x), SR); [print(q) for q in log]
