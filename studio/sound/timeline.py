"""Shared clock: loads script/timings/shots and resolves ANCHORs ("L03", "L03.e", "L03.w2+0.1", seconds, "S05", "S05.e", "end-0.4")."""
import json, os, re
OFF = lambda o: sum(float(x.replace(' ', '')) for x in re.findall(r'[+-]\s*\d*\.?\d+', o or ''))
class Episode:
    def __init__(s, d, timings=None, shots=None):
        s.dir = d; J = lambda f: json.load(open(os.path.join(d, f), encoding='utf8')); ex = lambda f: os.path.exists(os.path.join(d, f))
        s.timings_file = timings or ('timings.json' if ex('timings.json') else 'timings.draft.json'); s.draft = 'draft' in s.timings_file
        s.t = J(s.timings_file); s.script = J('script.json') if ex('script.json') else {'lines': []}; s.sh = J(shots or 'shots.json') if ex(shots or 'shots.json') else {'shots': []}
        s.lines = s.t['lines']; s.by = {l['id']: l for l in s.lines}; s.meta = {l['id']: l for l in s.script['lines']}; s.words = {}
        for w in s.t['words']: s.words.setdefault(w['line'], []).append(w)
        s.shots = s.sh['shots']; s.warn = []; s.dur = s.t.get('dur') or max(l['end'] for l in s.lines) + .5
        for q in s.shots: q['t0'] = s.at(q['at'])
        for i, q in enumerate(s.shots): q['t1'] = s.shots[i + 1]['t0'] if i + 1 < len(s.shots) else (s.at(s.sh['end']) if 'end' in s.sh else s.dur)
    def at(s, a, default=None):
        if isinstance(a, (int, float)): return float(a)
        m = re.match(r"^(L\w+):([\w']+)((?:\s*[+-]\s*\d*\.?\d+)*)$", str(a).strip())      # "L06:pop-0.2" = start of the word itself (survives small text edits)
        if m and m[1] in s.by:
            c = lambda w: re.sub(r"[^a-z0-9]", '', w.lower()); h = [w for w in s.words.get(m[1], []) if c(w['w']) == c(m[2])]
            if h: return h[0]['start'] + OFF(m[3])
            s.warn.append(f'{a}: word not in line'); return s.by[m[1]]['end'] - .3 + OFF(m[3])
        m = re.match(r'^([A-Za-z]\w*?)(?:\.(e|w(\d+)))?((?:\s*[+-]\s*\d*\.?\d+)*)$', str(a).strip())
        if not m:
            try: return float(a)
            except ValueError: s.warn.append(f'bad anchor {a!r}'); return default
        i, sub, w, off = m.groups(); off = OFF(off)
        if i == 'end': return s.dur + off
        if i in s.by:
            L = s.by[i]; t = L['start']
            if sub == 'e': t = L['end']
            elif w is not None:
                W = s.words.get(i, [])
                if not W: s.warn.append(f'{a}: no words')
                else:
                    if int(w) >= len(W): s.warn.append(f'{a}: line has only {len(W)} words')
                    t = W[min(int(w), len(W) - 1)]['start']
            return t + off
        q = next((q for q in s.shots if q['id'] == i), None)
        if q and 't0' in q: return (q.get('t1', q['t0']) if sub == 'e' else q['t0']) + off
        s.warn.append(f'unknown anchor {a!r}'); return default
    def track(s, v, t):
        """value of a constant or [[ANCHOR,value],...] track (step) at time t"""
        if not isinstance(v, list) or not v or not isinstance(v[0], list): return v
        r = v[0][1]
        for q in v:
            if s.at(q[0], 1e9) <= t + 1e-6: r = q[1]
        return r
    def shot_at(s, t):
        r = None
        for q in s.shots:
            if q['t0'] <= t + 1e-6: r = q
        return r
