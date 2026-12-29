"""python mix.py ../episodes/shorter [--voice file.wav] [--timings timings.json] [--sheet sheets/shorter.json] [--out dir] [--stems]
timings + shots + script + voice -> cues.json (absolute times), lipsync.json, mix.wav (48 kHz stereo, -14 LUFS, true peak <= -1.5 dBTP)."""
import sys, json, os, argparse, math, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from dsp import *
from timeline import Episode
import sfx, music, lipsync
HERE = os.path.dirname(os.path.abspath(__file__))
SPACE = {'lane': dict(rt=.5, pre=.032, wet=-21, bright=3400, size=2.8), 'tower': dict(rt=1.25, pre=.022, wet=-17, bright=4200, size=2.6), 'bedroom': dict(rt=.32, pre=.006, wet=-17, bright=4500, size=.8), 'bath': dict(rt=.32, pre=.006, wet=-17, bright=4500, size=.8), 'alp': dict(rt=.55, pre=.055, wet=-23, bright=2600, size=3.2), 'letterbox': dict(rt=.42, pre=.028, wet=-22, bright=3600, size=2.6), 'postcard': dict(rt=.32, pre=.006, wet=-18, bright=4500, size=.8), 'kitchen': dict(rt=.32, pre=.006, wet=-17, bright=4500, size=.8), 'square': dict(rt=.42, pre=.028, wet=-21, bright=3600, size=2.6), 'drain': dict(rt=1.35, pre=.018, wet=-11, bright=3400, size=2.2), 'room': dict(rt=.32, pre=.006, wet=-17, bright=4500, size=.8), 'out': dict(rt=.42, pre=.028, wet=-21, bright=3600, size=2.6)}
CUE_GAIN = {'shrink_slide': -9, 'grow_rise': -8, 'pop': -7, 'boing': -9, 'thud': -6, 'ding': -14, 'gasp_crowd': -8, 'crowd_murmur': -8, 'heartbeat': -5, 'clock_tick': -5, 'footsteps_run': -10, 'crickets': -9, 'birds': -8, 'wind': -6, 'splat': -8, 'record_scratch': -9, 'riser': -6, 'hit': -5, 'sparkle': -8, 'cheer': -9, 'whoosh': -9, 'door_slam': -5, 'door_creak': -10,
            'clang': -10, 'metal_roll': -9, 'water_jet': -11, 'splash': -9, 'crack': -4, 'scribble': -16, 'honk': -13, 'toy_car': -15, 'wood_clatter': -8, 'grate_rip': -6, 'metal_strain': -11, 'crunch': -13, 'squeak': -14, 'soup_bubbles': -12, 'slurp': -11, 'gulp': -8, 'crack_small': -7, 'step': -11, 'step_small': -11,
            'bell_herd': -9, 'bell_mid': -11, 'bell_small': -9, 'giant_step': -3, 'giant_step_soft': -4, 'snow_step': -11, 'gust': -9, 'gust_stop': -6, 'whip_snow': -9, 'snow_slide': -12, 'tumble': -7, 'gate_rattle': -11, 'bolt': -7, 'postcard': -9, 'creak_giant': -10, 'breath_giant': -10, 'pat': -9, 'chalk_long': -11, 'chalk_short': -10, 'watch_click': -12, 'watch_snap': -7, 'cloth_rip': -7, 'cloth_flap': -11, 'goat': -13,
            'hum_up': -8, 'hum_up2': -9, 'hum_down': -9, 'hum_posy': -11, 'choir_hum': -10, 'towerbell': -3, 'bell_creak': -15, 'jar_clink': -8, 'lamp_blink': -15, 'lamps_off': -4, 'light_crawl': -14, 'light_fly': -13, 'wall_through': -7, 'land_roof': -3, 'coat_flap': -9, 'gold_bloom': -7, 'glass_crack': -4, 'glass_burst': -4}      # dB for gain 1.0, tuned so that loudness (not peak) is even
ACCENT = {'giant_step', 'giant_step_soft', 'cloth_rip', 'watch_snap', 'gust_stop', 'bolt', 'hit', 'pop', 'crack', 'crack_small', 'grate_rip', 'door_slam', 'towerbell', 'lamps_off', 'wall_through', 'land_roof', 'glass_crack', 'glass_burst', 'gold_bloom', 'hum_up', 'hum_up2', 'hum_down', 'hum_posy'}
IMPACT = {'tumble', 'postcard', 'hit', 'thud', 'splat', 'clang', 'splash', 'crack', 'crack_small', 'door_slam', 'wood_clatter', 'pop', 'ding', 'grate_rip', 'honk', 'boing', 'squeak'}      # must sit on something you can see
FAM = {'splash': 'water', 'splat': 'water', 'water_jet': 'water'}
WALK = {'walk': (1.75, .58, 3.2), 'run': (2.5, .40, 4.6), 'sneak': (1.5, .58, 3.2)}            # step length, share of ground contact, fastest leg rate: the numbers of engine/src/pose.js + main.js
def _hash(s):
    h = 2166136261
    for c in s: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return h
def visual_events(ep):
    """[(time, shot, what)] = every moment where the picture visibly changes in an instant: cuts, prop landings, cracks, splashes, size changes, actions, arrivals"""
    V = []
    for q in ep.shots:
        i = q['id']; V.append((q['t0'], i, 'cut')); add = lambda a, w: V.append((ep.at(a), i, w)) if ep.at(a) is not None else None
        for p in q.get('props', []):
            for k in p.get('path', []): add(k[0], p['id'] + ' path')
            for k in (p.get('on') or [])[:1]: add(k, p['id'] + ' on')
            c = (p.get('params') or {}).get('crack')
            if isinstance(c, list): [add(a[0], p['id'] + ' crack') for a, b in zip(c, c[1:]) if b[1] - a[1] > .05]
        for f in q.get('fx', []): add(f['at'], 'fx ' + f['type'])
        for a in q.get('actors', []):
            for r in ramps(ep, a): V += [(r[0], i, a['id'] + ' size'), (r[1], i, a['id'] + ' size end')]
            for c in a.get('acts', []):
                add(c['at'], f"{a['id']} {c.get('pose')}")
                if 'to' in c: V.append((ep.at(c['at']) + c.get('dur', .8), i, a['id'] + ' arrives'))
    return [v for v in V if v[0] is not None]
def cracks(ep):
    """[(t, amount, shot)] pencil cracks that the picture shows (props with params.crack = [[ANCHOR, 0..1], ...])"""
    return [(ep.at(a[0]), b[1] - a[1], q['id']) for q in ep.shots for p in q.get('props', []) if isinstance((p.get('params') or {}).get('crack'), list) for a, b in zip(p['params']['crack'], p['params']['crack'][1:]) if b[1] - a[1] > .11 and q['t0'] - .05 <= ep.at(a[0]) < q['t1']]
def footfalls(ep):
    """the moments when a drawn foot touches the ground, from the same formula the engine animates the legs with -> [(t, scale, shot, x)]"""
    H = {k: v / 5 for k, v in ep.sh.get('heights', {}).items()}; o = []
    for q in ep.shots:
        for a in q.get('actors', []):
            p = list(a.get('pos', [0, 0, 0])); p = list(p[0][1]) if isinstance(p[0], list) else p; seed = (_hash(a['id']) % 97) / 97 * 6; A = a.get('acts', [])
            for i, c in enumerate(A):
                if 'to' not in c: continue
                d = max(.05, c.get('dur', .8)); t0 = ep.at(c['at']); L = math.hypot(c['to'][0] - p[0], c['to'][2] - p[2]); g = c.get('pose'); end = min(q['t1'], ep.at(A[i + 1]['at']) if i + 1 < len(A) else 1e9, t0 + d); p0, p = p, list(c['to'])
                if g not in WALK or c.get('glide') or L < .05: continue
                S, duty, fm = WALK[g]; cyc = S / duty
                sc = np.interp(t0 + d / 2, *zip(*[(ep.at(x[0]), x[1]) for x in a['scale']])) if isinstance(a.get('scale'), list) else a.get('scale', 1)
                k = sc * H.get(a['id'], 1); rate = min(L / d / k / cyc, fm * .75); ph = lambda t: rate * (t - t0) + seed * .37                       # cycles; a foot lands at every half cycle
                n = math.ceil(ph(max(t0, q['t0'])) * 2)
                while True:
                    t = t0 + (n / 2 - seed * .37) / rate; n += 1
                    if t >= end - .01: break
                    u = (t - t0) / d; o.append((t, float(k), q['id'], (screen_x(q, [p0[j] + (p[j] - p0[j]) * u for j in range(3)]) - .5) * .8, g))
    return o
def set_space(ep, s):
    if s in SPACE: return SPACE[s]
    d = next((p.get('desc', '') for p in ep.script.get('places', []) if p['id'] == s), '').lower() + s; return SPACE['drain' if any(w in d for w in ('drain', 'cave', 'tunnel', 'cellar')) else 'room' if any(w in d for w in ('room', 'kitchen', 'inside', 'house', 'school', 'shop')) else 'out']
def screen_x(q, p):
    """0..1 horizontal screen position of a world point through the shot's camera"""
    try:
        c = q['cam']; f = np.array(c['look'], float) - c['pos']; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); d = np.array(p, float) - c['pos']; z = d @ f
        return .5 if z < .1 else float(np.clip(.5 + (d @ r) / z / (2 * math.tan(math.radians(c.get('fov', 40)) / 2) * 9 / 16), -.3, 1.3))
    except Exception: return .5
def actor(q, i): return next((a for a in (q or {}).get('actors', []) if a['id'] == i), None)
def ramps(ep, a):
    """[(t0,t1,v0,v1)] of the scale changes of an actor (constant stretches skipped)"""
    k = [(ep.at(x[0]), x[1]) for x in a['scale']] if isinstance(a.get('scale'), list) else []; return [(t0, t1, u, v) for (t0, u), (t1, v) in zip(k, k[1:]) if abs(u - v) > .02] or ([(k[0][0], k[0][0] + .35, 1, 0)] if len(k) == 1 else [])
def visual_scale(ep): return [dict(t0=a0, t1=a1, v0=u, v1=v, actor=a['id'], shot=q['id'], pos=a.get('pos')) for q in ep.shots for a in q.get('actors', []) for a0, a1, u, v in ramps(ep, a) if a0 < q['t1'] and a1 > q['t0']]

def collect(ep, sheet):
    """all sound events with final absolute times"""
    ev = []; VS = visual_scale(ep); used = {}
    def add(t, cue, gain=.8, src='shots', shot=None, dur=None, variant=None, pan_=0., visual=None, note=None):
        b = cue.replace('_np', ''); v = used.get(b, 0) if variant is None else variant; used[b] = used.get(b, 0) + 1
        if cue not in sfx.SFX: ep.warn.append(f'unknown cue {cue}'); return
        ev.append(dict(t=round(float(t), 4), cue=cue, gain=gain, gain_db=round(CUE_GAIN.get(b, -9) + float(todb(max(gain, .01))), 1), variant=v % 3, dur=None if dur is None else round(float(dur), 3), pan=round(float(np.clip(pan_, -.4, .4)), 2), src=src, shot=shot, visual_t=None if visual is None else round(float(visual), 4), visual=note))
    raw = [(q, s) for q in ep.shots for s in q.get('sfx', [])]; sj = f'{ep.dir}/steps.json'; GS = json.load(open(sj)) if os.path.exists(sj) else []      # engine/render.mjs --steps: footfalls of the mountains, measured from the drawn feet
    if GS: raw = [(q, s) for q, s in raw if s['cue'] != 'giant_step']
    if not raw:                                                              # no shot list yet: take the script's cues, spread over the line
        for l in ep.lines:
            c = [x for x in ep.meta.get(l['id'], {}).get('sfx', [])]
            for i, x in enumerate(c): raw.append((dict(id=None, t0=l['start'], t1=l['end']), dict(at=l['start'] + (l['end'] - l['start']) * (i + 1) / (len(c) + 1), cue=x)))
    raw = [(q, s) for q, s in raw if ep.at(s['at']) is not None]                # bad anchors are reported as warnings, never fatal
    CR = cracks(ep); FF = footfalls(ep); VE = visual_events(ep); raw = [(q, s) for q, s in raw if not (s['cue'] == 'hit' and any(abs(ep.at(s['at']) - c[0]) < .3 for c in CR))]      # a pencil cracks, it does not go boom
    fg = {q['id']: s.get('gain', .6) for q, s in raw if s['cue'] == 'footsteps_run'}; walked = {f[2] for f in FF}; raw = [(q, s) for q, s in raw if not (s['cue'] == 'footsteps_run' and q.get('id') in walked)]
    times = [(ep.at(s['at']), s['cue']) for q, s in raw]; cuts = [q['t0'] for q in ep.shots]
    for q, s in raw:
        t, c = ep.at(s['at']), s['cue']; g = s.get('gain', .8); d = s.get('dur'); p = 0; vis = None; nt = None
        if c in ('shrink_slide', 'grow_rise'):
            sgn = -1 if c == 'shrink_slide' else 1; K = [r for r in VS if (r['v1'] - r['v0']) * sgn > 0 and abs(r['t0'] - t) < .3]
            if K:
                r = min(K, key=lambda r: abs(r['t0'] - t)); grp = [x for x in VS if x['shot'] == r['shot'] and x['actor'] == r['actor'] and (x['v1'] - x['v0']) * sgn > 0 and x['t0'] >= r['t0'] - .01]
                end = r['t1']
                for x in grp:
                    if x['t0'] - end < .3 and not any(abs(tt - x['t0']) < .12 and cc == c and tt > t + .05 for tt, cc in times): end = max(end, x['t1'])      # two steps under one sound
                p = (screen_x(q, r['pos']) - .5) * .8; vis = r['t0'] if sgn < 0 else end; nt = f"{r['actor']} scale {r['v0']}>{r['v1']}"
                if sgn < 0: t = r['t0']; d = float(np.clip(end - t, .32, 1.7))                 # snapped to the frame where the body starts to change
                else:                                                          # the rise ENDS when the body has its new size, or on the pop if the shot has one
                    pp = [tt for tt, cc in times if cc == 'pop' and t - .05 <= tt <= end + .1]; end = pp[0] if pp else end; vis = end; d = float(np.clip(end - t, .30, 1.5)); t = end - d
            d = d or .6
            if any(cc == 'pop' and -.16 < tt - (t + d) < .2 for tt, cc in times): c += '_np'
        elif c == 'riser':                                                     # a riser is stretched so that it peaks exactly on the next hit / cut / line
            nxt = [x for x in cuts + [l['start'] for l in ep.lines] if x > t + .5]; e = min(nxt) if nxt else t + 1.5; j = [x for x in cuts if 0 <= x - e < .35]; e = j[0] if j else e; d = float(np.clip(e - t, .5, 3)); vis = e; nt = 'peaks on next cut/line'
        elif c in ('footsteps_run', 'crowd_murmur', 'crickets', 'wind', 'birds') and d is None: d = float(np.clip(q['t1'] - t, {'footsteps_run': .4, 'crowd_murmur': 1.6, 'crickets': 1.0}.get(c, .8), 3))
        elif c == 'clock_tick' and d is None: d = float(np.clip(q['t1'] - t, .8, 2.5))
        elif c == 'pop':
            K = [r for r in VS if abs(r['t0'] - t) < .15 or abs(r['t1'] - t) < .15]
            if K: r = K[0]; vis = min((r['t0'], r['t1']), key=lambda x: abs(x - t)); t = vis; p = (screen_x(q, r['pos']) - .5) * .8; nt = r['actor'] + ' scale snap'
        add(t, c, g, 'shots' if q.get('id') else 'script', q.get('id'), d, s.get('variant'), p, vis, nt)
    for i, (t, k, sh, x, g) in enumerate(FF): add(t, 'step_small' if k < .45 else 'step', fg.get(sh, .4) * (1 if i % 2 else .85), 'footfall', sh, None, i, x, t, 'foot touches ground')
    for t, sh, i, x, d, k in GS:                                               # near and big = loud; far herd = a soft thud
        g = float(np.clip((34 / d) ** .9 * k ** .7, .12, 1.15)); add(t, 'giant_step' if d < 60 else 'giant_step_soft', g, 'mountain', sh, None, None, (x - .5) * .8, t, f'foot of mountain {i} lands') if not any(e['cue'].startswith('giant_step') and abs(e['t'] - t) < .16 for e in ev) else None
    for t, a, sh in CR: add(t, 'crack' if a >= .3 else 'crack_small', 1.0 if a >= .3 else float(np.clip(.35 + 1.6 * a, .4, .85)), 'crack', sh, None, None, 0, t, f'pencil cracks by {a:.2f}')
    for q in ep.shots:
        for p in q.get('props', []):
            if p.get('type') == 'splash' and p.get('on') and not any(FAM.get(e['cue']) == 'water' and abs(e['t'] - ep.at(p['on'][0])) < .3 for e in ev): add(ep.at(p['on'][0]), 'splash', .55, 'prop', q['id'], None, None, 0, ep.at(p['on'][0]), 'splash appears')
    for s in sheet.get('foley', []):
        t = ep.at(s['at']); d = s.get('dur')
        if t is None or any(e['src'] != 'sheet' and (e['cue'] == s['cue'] or FAM.get(e['cue'], 0) == FAM.get(s['cue'], 1)) and abs(e['t'] - t) < s.get('unless_near', .25) for e in ev): continue      # the shot list already has it
        if 'until' in s: d = max(.25, ep.at(s['until']) - t)
        c = s['cue']; h = sfx.make(c, s.get('variant', 0), d)[1] if c == 'grate_rip' else 0; q = ep.shot_at(t + .02); add(t, c, s.get('gain', .6), 'sheet', q and q['id'], d, s.get('variant'), s.get('pan', 0))
        if h: ev[-1]['hit'] = h
    if not any('foley' in k for k in sheet):                                   # generic episodes: let moving props sound by themselves
        AUTO = {'waterjet': 'water_jet', 'splash': 'splash', 'toycar': 'toy_car'}
        for q in ep.shots:
            for p in q.get('props', []):
                if p.get('type') in AUTO and not any(abs(e['t'] - q['t0']) < .3 and e['cue'] == AUTO[p['type']] for e in ev): t = ep.at(p['on'][0]) if p.get('on') else q['t0']; add(max(t, q['t0']), AUTO[p['type']], .5, 'prop', q['id'], min(q['t1'] - max(t, q['t0']), 3) if AUTO[p['type']] != 'splash' else None)
    for e in ev:                                                               # impacts snap onto the picture event next to them (<= 0.1 s) and remember which one it is
        if e['visual_t'] is None and e['cue'] in IMPACT:
            n = [v for v in VE if abs(v[0] - e['t']) <= .1 and (v[1] == e['shot'] or v[2] == 'cut')]
            if n: b = min(n, key=lambda v: (abs(v[0] - e['t']) + (0 if 'path' in v[2] or 'on' in v[2].split() or 'size' in v[2] else .02))); e['t'] = round(max(0., b[0]), 4) if e['cue'] != 'grate_rip' else e['t']; e['visual_t'] = round(b[0], 4); e['visual'] = b[2]
    ev = [e for e in ev if e['t'] < ep.dur - .02]; ev.sort(key=lambda e: e['t']); return ev

def load48(f):
    x, sr = sf.read(f, always_2d=True); x = x.mean(1); g = math.gcd(SR, sr); return x if sr == SR else resample_poly(x, SR // g, sr // g)
def glue(x, thr=-20, ratio=2.2, att=.006, rel=.12, hop=48):
    e = todb(env_follow(x, att, rel, hop)); g = -np.maximum(0, e - thr) * (1 - 1 / ratio); c = db(ctl_to_audio(g, len(x), hop)).astype(np.float32); return x * (c[:, None] if x.ndim == 2 else c)
def smooth_gate(on, n, att, rel, look=0., hop=48):
    """on: bool per control frame -> 0..1 curve with attack/release (seconds) and look-ahead"""
    k = n // hop + 1; on = np.pad(on.astype(float), (0, max(0, k - len(on))))[:k]; L = int(look * SR / hop); on = np.concatenate([on[L:], np.zeros(L)]) if L else on; o = np.zeros(k); s = 0; a, r = 1 - np.exp(-hop / SR / att), 1 - np.exp(-hop / SR / rel)
    for i, v in enumerate(on): s += (v - s) * (a if v > s else r); o[i] = s
    return ctl_to_audio(o, n, hop)
def want_sign(m_): return m_.get('emotion') in ('whisper', 'warm')
def voice_bus(ep, x):
    """per line: contrast-safe level, tone, room of the place, small pan. Timing is never touched."""
    n = N(ep.dur); x = np.pad(x, (0, max(0, n - len(x))))[:n]; x = hp(x, 78, 2); dry = np.zeros((n, 2), np.float32); wets = {}; info = []; L = ep.lines
    e = env_follow(x, .002, .02); ed = lambda i: 0 if i == 0 else cut_[i]; cut_ = [0]
    for a, b in zip(L, L[1:]):                                                    # split in the quietest spot between two lines
        i, j = int((a['end'] - .03) * 1000), int((b['start'] + .01) * 1000); i = min(i, j - 5); cut_.append((i + int(np.argmin(e[i:j]))) / 1000 if j > i else b['start'])
    cut_.append(ep.dur); lv = [lufs(x[N(l['start']):N(l['end'])]) for l in L]; ok = [v for v in lv if v > -60]; med = float(np.median(ok)) if ok else -20
    for i, l in enumerate(L):
        a, b = N(cut_[i]), N(cut_[i + 1]); s = x[a:b].copy(); f = min(N(.004), len(s) // 2); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f); d = lv[i] - med
        tgt = np.clip(d, -4, 3) + .5 * (d - np.clip(d, -4, 3)); m_ = ep.meta.get(l['id'], {}); want = {'whisper': -6, 'sad': -3, 'warm': -2.5, 'angry': 4, 'scared': 3, 'shocked': 3, 'excited': 1.5}.get(m_.get('emotion'), 0) * (1 if want_sign(m_) else m_.get('intensity', .5)); tgt += np.clip(want - tgt, -2.5, 2.5) if want and (want - tgt) * want > 0 else 0      # if the acting came out flat, lean a little toward the written emotion
        tgt = float(np.clip(tgt, -7, 4.5)); s *= db(tgt - d - med - 18)                    # keeps shouts loud and whispers soft, tames extremes
        s = peq(peq(s, 280, -1.5, 1.0), 3300, 1.8, .9); q = ep.shot_at((l['start'] + l['end']) / 2); p = 0
        if not actor(q, l['speaker']): q = next((z for z in ep.shots if z['t0'] < l['end'] - .1 and z['t1'] > l['start'] + .1 and actor(z, l['speaker'])), q)      # off screen: he stays in the place where we saw him
        if l['speaker'] != 'narrator':
            A = actor(q, l['speaker']); p = float(np.clip((screen_x(q, A['pos']) - .5) * .5, -.18, .18)) if A and A.get('pos') else 0; st = q['set'] if q else 'square'; w = wets.setdefault(st, np.zeros((n, 2), np.float32)); w[a:b] += pan(s, p)
        dry[a:b] += pan(s, p) * np.sqrt(2) / 1.0; info.append(dict(line=l['id'], speaker=l['speaker'], raw_vs_median_db=round(d, 1), mixed_vs_median_db=round(tgt, 1), pan=round(p, 2), room=(q or {}).get('set') if l['speaker'] != 'narrator' else 'dry'))
    g = glue(dry, -14, 1.8); out = g
    for st, w in wets.items(): sp = set_space(ep, st); ir = room_ir(sp['rt'], sp['pre'], sp['bright'], seed=41, size=sp['size']); out = out + hp(convolve(w, ir)[:n], 200) * db(sp['wet']) * np.sqrt(2)
    return out.astype(np.float32), info
def band_ratio(vb, bb, l):
    """speech over background in dB, 300-4000 Hz, 20 ms frames in which the voice is active"""
    i, j = N(l['start']), N(l['end']); h = 960; k = (min(j, len(vb)) - i) // h; v = (vb[i:i + k * h].reshape(k, h).astype(float) ** 2).mean(1); b = (bb[i:i + k * h].reshape(k, h).astype(float) ** 2).mean(1); a = v > np.percentile(v, 95) * 10 ** -2.0
    return float(10 * np.log10(v[a].mean() / (b[a].mean() + 1e-12)))
F4 = np.float32
def mark(k):
    if os.environ.get('MEM'):
        import resource; print(k, 'rss now', int(int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6), 'peak', resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, file=sys.stderr, flush=True)
def main(a):
    polite()
    d = a.ep; ep = Episode(d, a.timings, a.shots); n = N(ep.dur); vf = a.voice or next((f for f in (f'{d}/voice/voice.wav', f'{d}/voice.wav') if os.path.exists(f)), None)
    if not vf: sys.exit('no voice.wav (use --voice)')
    sf_ = a.sheet or f'{HERE}/sheets/{os.path.basename(os.path.abspath(d))}.json'; sheet = json.load(open(sf_, encoding='utf8')) if os.path.exists(sf_) else dict(music=music.auto_sheet(ep)); out = a.out or d
    raw = load48(vf).astype(F4); V, vinfo = voice_bus(ep, raw); V *= F4(db(-17 - lufs(V))); lip = lipsync.build(ep, np.pad(raw, (0, max(0, n - len(raw))))); json.dump(lip, open(f'{out}/lipsync.json', 'w'))
    extra = []
    for s in sheet.get('replay', []):                                         # an old line comes back under a flashback: same audio, softer and further away; the mouth of the speaker follows
        W_ = ep.words[s['line']]; a, b = W_[s['w'][0]]['start'] - .03, W_[s['w'][1]]['end'] + .06; t = ep.at(s['at']); y = fade(raw[N(a):N(b)].astype(float), .01, .05); y = y * db(-17 - lufs(y) + s.get('gain', -3)); i = N(t); m_ = min(len(y), n - i); st = pan(lp(hp(y, 180), 5200), s.get('pan', 0)) * np.sqrt(2); w = convolve(st, room_ir(1.4, .03, 3000, seed=47, size=2.4)); V[i:i + m_] += st[:m_].astype(F4); j = min(len(w), n - i); V[i:i + j] += (w[:j] * db(-9)).astype(F4)
        who = ep.by[s['line']]['speaker']; ex = [[round(q - a + t, 4), v] for q, v in lip.get(who, []) if a <= q <= b]; lip[who] = sorted(lip.get(who, []) + ([[round(ex[0][0] - .034, 4), 0.0]] + ex + [[round(ex[-1][0] + .034, 4), 0.0]] if ex else [])); json.dump(lip, open(f'{out}/lipsync.json', 'w')); ep.replays = getattr(ep, 'replays', []) + [(t, t + b - a)]; extra.append([who, t, t + b - a])
    for s in sheet.get('oncam', []):                                          # words of the narrator that a character says into the camera: the real voice moves this mouth too
        W_ = ep.words[s['line']]; k0 = int(W_[s['w'][0]]['start'] * 30) - 1; k1 = int(np.ceil(W_[s['w'][1]]['end'] * 30)) + 2; o = lipsync.openness(raw.mean(1) if raw.ndim == 2 else raw, k0, k1 - k0); o[0] = o[-1] = 0
        lip[s['who']] = sorted(lip.get(s['who'], []) + [[round((k0 + k) / 30, 4), round(float(q), 3)] for k, q in enumerate(o)]); json.dump(lip, open(f'{out}/lipsync.json', 'w')); extra.append([s['who'], k0 / 30, k1 / 30])
    json.dump(extra, open(f'{out}/mouth_extra.json', 'w'))
    mark('voice'); act = np.zeros(n // 48 + 1)
    for l in ep.lines: act[int(l['start'] * 1000):int(l['end'] * 1000)] = 1
    for a, b in getattr(ep, 'replays', []): act[int(a * 1000):int(b * 1000)] = 1
    ve = env_follow(V, .003, .06); on = (todb(ve[:len(act)]) > -42) & (act[:len(ve)] > 0); duck = smooth_gate(on, n, .035, .30, look=.07)      # 0..1, opens again in real pauses
    M, tail, mlog = music.render(sheet['music'], ep); M = M[:n]; M = np.pad(M, ((0, n - len(M)), (0, 0))); MG = -3.5
    u = duck[:, None].astype(F4); Mx = (peq(peq(M, 2400, -5, .7), 500, -3, .8).astype(F4) * u + M * (1 - u)) * db(MG - 7.5 * duck).astype(F4)[:, None]; del M, u                                         # level duck + spectral pocket for the voice
    mark('music')
    # ambience: one bed per place, 60 ms cross-fades on the cuts
    A = np.zeros((n, 2), np.float32); segs = [(q['t0'], q['t1'], q['set'], q.get('light', 'day')) for q in ep.shots] or [(0, ep.dur, 'square', 'day')]; alog = []
    def bed(name, t0, t1, g):
        x = sfx.ambience(name); i, j = N(t0 - .03), N(t1 + .03); i = max(0, i); j = min(n, j)
        if j <= i: return
        k = np.arange(i, j) % len(x); f = np.minimum(1, np.minimum(np.arange(j - i), np.arange(j - i)[::-1]) / N(.06)); y = x[k] / rms(x) * db(g); A[i:j] += y * f[:, None]; alog.append(dict(name=name, t0=round(i / SR, 2), t1=round(j / SR, 2), db=g))
    grp = []
    for s in segs:
        sp = set_space(ep, s[2]); nm = 'alp' if s[2] == 'alp' else 'drain' if sp is SPACE['drain'] else 'room' if sp in (SPACE['kitchen'], SPACE['room']) else {'day': 'day', 'golden': 'golden', 'dusk': 'golden', 'night': 'night', 'jarnight': 'night', 'jardark': 'night', 'jarbell': 'golden'}.get(s[3], 'day')
        if grp and grp[-1][2] == nm and abs(grp[-1][1] - s[0]) < .01: grp[-1][1] = s[1]
        else: grp.append([s[0], s[1], nm])
    for t0, t1, nm in grp: bed(nm, t0, t1, {'alp': -44, 'day': -43, 'golden': -44, 'night': -44, 'room': -46, 'drain': -38}[nm])
    for s in sheet.get('ambience', []):
        t0, t1 = ep.at(s['from']), ep.at(s['to'])
        for q in ep.shots or [dict(t0=t0, t1=t1, set=None)]:
            if s.get('sets') and q['set'] not in s['sets']: continue
            if min(t1, q['t1']) - max(t0, q['t0']) > .05: bed(s['name'], max(t0, q['t0']), min(t1, q['t1']), -38 + s.get('gain', 0))
    CV = np.zeros((n, 2), np.float32)
    for s in sheet.get('curves', []):                                         # a bed whose level follows a hand-drawn curve [[ANCHOR, dB], ...] (the wind); not ducked as hard as music
        k = [(ep.at(a), g) for a, g in s['curve']]; x = sfx.ambience(s['name']); y = x[np.arange(n) % len(x)] / rms(x); c = db(np.interp(np.arange(0, n, 48) / SR, *zip(*k))); c[c < db(-79)] = 0; CV += y * ctl_to_audio(c, n)[:, None]; alog.append(dict(name=s['name'], curve=[(round(a, 2), g) for a, g in k]))
    sg = np.zeros(n, F4)
    for s in sheet.get('silences', []):
        i, j = N(ep.at(s['from'])), min(n, N(ep.at(s['to']))); r = np.zeros(n); r[i:j] = 1; k = N(.12); r = np.convolve(r, np.ones(k) / k, 'same') if j > i else r; sg += s.get('amb', -8) * r
    A *= db(sg - 3 * duck)[:, None].astype(F4); A += CV * db(-5 * duck)[:, None].astype(F4); del CV
    mark('amb')
    # effects
    ev = collect(ep, sheet); S = np.zeros((n, 2), np.float32); W = {}
    for e in ev:
        x, h = sfx.make(e['cue'], e['variant'], e['dur']); h = 0 if e['cue'] == 'riser' else h; t = e['t'] - h; i0, i1 = N(max(0, t)), N(t + len(x) / SR); voc = float(duck[min(n - 1, N(max(0, e['t']))):min(n, N(e['t'] + min(.35, len(x) / SR))) + 1].mean()); g = e['gain_db'] - voc * (2 if e['cue'] in ACCENT else 4.5)       # quieter under words
        y = stereo(x, e['pan']) * (1 if x.ndim == 2 else np.sqrt(2)); e['mix_db'] = round(g, 1); place(S, y, t, db(g)); q = ep.shot_at(e['t'] + .01); st = q['set'] if q else 'square'; place(W.setdefault(st, np.zeros((n, 2), np.float32)), y, t, db(g)); e['len'] = round(len(x) / SR, 3); e['hit'] = round(h, 3)
    u2 = (duck[:, None] * .75).astype(F4); S = S * (1 - u2) + peq(S, 2300, -5, .7).astype(F4) * u2; del u2
    for st, w in W.items(): sp = set_space(ep, st); S += convolve(w, room_ir(sp['rt'], sp['pre'], sp['bright'], seed=43, size=sp['size']))[:n] * F4(db(sp['wet'] - 1))
    W.clear(); del act; guard = np.zeros(n // 48 + 1); need = 10.0; sb = lambda y: bp(y.mean(1), 300, 4000)                         # guard: inside every line the voice stays 10 dB over everything else in 300-4000 Hz (only active speech is counted)
    vb, bb = sb(V), sb(Mx + S + A); rep = []
    for l in ep.lines: r = band_ratio(vb, bb, l); guard[int(l['start'] * 1000):int(l['end'] * 1000)] = min(0, r - need); rep.append(r)
    if guard.min() < -.2: k = np.hanning(121); k /= k.sum(); c = db(ctl_to_audio(np.convolve(np.pad(guard, 60, mode='edge'), k, 'valid'), n)).astype(F4)[:, None]; Mx *= c; S *= c; A *= c
    del vb, bb
    if tail is not None and sheet.get('loop'): k = min(len(tail), n); Mx[:k] += (tail[:k] * db(MG - 9)).astype(F4)                    # the last notes ring over the loop point into the first second
    mark('sfx'); B = V + Mx + S + A; g = -14 - lufs(B); gr = 0
    for _ in range(4): Y, gr = limiter(B * F4(db(g)), -1.7); g += np.clip(-14 - lufs(Y), -3, 3)
    Y, gr = limiter(B * F4(db(g)), -1.7); f = N(.003); Y[-f:] *= np.linspace(1, 0, f)[:, None]; Y[:12] *= np.linspace(0, 1, 12)[:, None]
    mark('master'); sf.write(f'{out}/mix.wav', Y, SR, subtype='PCM_24'); sd = f'{HERE}/out/{os.path.basename(os.path.abspath(d))}'; os.makedirs(sd, exist_ok=True)
    for nm, s in (('voice', V), ('music', Mx), ('sfx', S), ('amb', A)): sf.write(f'{sd}/stem_{nm}.wav', s * F4(db(g)), SR, subtype='FLOAT')
    cues = dict(dur=ep.dur, timings=ep.timings_file, voice=os.path.abspath(vf), master_gain_db=round(float(g), 2), limiter_max_reduction_db=round(gr, 1), lufs=round(lufs(Y), 2), true_peak_dbtp=round(true_peak_db(Y), 2), events=ev, music=mlog, silences=[dict(t0=round(ep.at(s['from']), 3), t1=round(ep.at(s['to']), 3), why=s.get('why')) for s in sheet.get('silences', [])], ambience=alog, voice_lines=vinfo, warnings=ep.warn)
    json.dump(cues, open(f'{out}/cues.json', 'w'), indent=1); sep = lambda s, m_: float(np.mean([lufs(s[N(l['start']):N(l['end'])]) for l in ep.lines]))
    print(f"mix.wav {ep.dur:.2f}s  LUFS {cues['lufs']}  TP {cues['true_peak_dbtp']}  limiter max {gr:.1f} dB  events {len(ev)}  warnings {ep.warn}")
    bg = (Mx + S + A) * F4(db(g)); vv = V * F4(db(g)); r = [(l['id'], lufs(vv[N(l['start']):N(l['end'])], False) - lufs(bg[N(l['start']):N(l['end'])], False)) for l in ep.lines]; vb, bb = sb(vv), sb(bg); print('line  speaker  emotion    voice LUFS  over bed (dB, 300-4000 Hz)  room')
    for l, i in zip(ep.lines, vinfo): i.update(lufs=round(lufs(vv[N(l['start']):N(l['end'])], False), 1), over_bed_db=round(band_ratio(vb, bb, l), 1)); print(f"{l['id']}   {l['speaker']:8s} {ep.meta.get(l['id'], {}).get('emotion', ''):10s} {i['lufs']:6.1f}      {i['over_bed_db']:5.1f}{'  LOW' if i['over_bed_db'] < 8 else ''}   {i['room']}")
    json.dump(cues, open(f'{out}/cues.json', 'w'), indent=1)
    for q in mlog: print('  music', q)
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('ep'); [p.add_argument('--' + k) for k in ('voice', 'timings', 'shots', 'sheet', 'out')]; main(p.parse_args())
