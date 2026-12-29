"""python sync_check.py final.mp4 ../episodes/shorter [--no-asr] [--no-video] [--draft-ok] [--json FILE]
Objective sync + loudness test of the finished video. Every finding gets the priority a VIEWER would give it (config/approved.json "sync", "audio"):
P0 critical, P1 high = fix, exit 1.   P2 = look once, fix if it is cheap.   P3 = nobody notices, leave it."""
import sys, json, os, subprocess, argparse, re, tempfile, numpy as np, soundfile as sf
from scipy.signal import fftconvolve
from dsp import *
from timeline import Episode
import sfx, lipsync
from mix import load48, collect, visual_scale, band_ratio
HERE = os.path.dirname(os.path.abspath(__file__)); F = 1 / 30; ROWS = []
CFG = json.load(open(os.environ.get('YT_CONFIG') or f'{HERE}/../../config/approved.json')); Y = CFG['sync']; AU = CFG['audio']
def row(name, ok, val, lim, info='', sev='P1'): ROWS.append((name, 'P3' if ok is None else 'PASS' if ok else sev, val, lim, info))
def level(x, lim): return 'P0' if x >= lim[2] else 'P1' if x >= lim[1] else 'P2' if x >= lim[0] else 'P3'      # lim = seconds from which it is P2, P1, P0
def ff(*a): return subprocess.run(a, capture_output=True, text=True)
def probe(f): return json.loads(ff('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f).stdout)
def audio(f):
    """decoded on the presentation clock: a start offset of the stream is kept as leading silence"""
    with tempfile.TemporaryDirectory() as t: ff('ffmpeg', '-y', '-v', 'error', '-i', f, '-map', '0:a:0', '-af', 'aresample=48000:async=1:first_pts=0', '-ac', '2', '-c:a', 'pcm_f32le', t + '/a.wav'); return sf.read(t + '/a.wav')[0]
def ncc(x, tpl, t, win=.25):
    """best lag (s) of template tpl expected at time t in x, and its normalised correlation"""
    q = N(max(1, win)) + 1; i = N(t) - N(win) + q; a = np.pad(x, (q, q + len(tpl)))[i: i + len(tpl) + 2 * N(win)]
    if len(a) < len(tpl) + 2 or rms(tpl) < 1e-5: return 0, 0
    c = fftconvolve(a, tpl[::-1], 'valid'); e = np.sqrt(np.maximum(np.convolve(a ** 2, np.ones(1), 'same').cumsum(), 0)); cs = np.concatenate([[0], np.cumsum(a ** 2)]); en = np.sqrt(np.maximum(cs[len(tpl):] - cs[:-len(tpl)], 1e-12))[:len(c)]
    r = c[:len(en)] / en / np.sqrt(np.sum(tpl ** 2)); k = int(np.argmax(r)); return k / SR - win, float(r[k])
def edges(tr, x, l):
    """one long hiss ("shhh") has a flat curve and no peak to compare: mouth and sound must then start and stop together (1.5 to 2 frames)"""
    m = [t for t, v in tr if v > .05 and l['start'] - .1 <= t <= l['end'] + .2]; i = N(max(0, l['start'] - .2)); e = np.array([rms(x[i + k * 480:i + k * 480 + 480]) for k in range(int((l['end'] - l['start'] + .2) * 100))]); on = np.where(e > e.max() * .1)[0]
    return bool(m) and abs(i / SR + on[0] / 100 - m[0]) < .05 and abs(i / SR + (on[-1] + 1) / 100 - m[-1]) < .07
def cuts_video(f):
    """per-frame difference signal of the picture at 90x160 -> (diff array, fps)"""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:v:0', '-vf', 'fps=30,scale=54:96,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout; v = np.frombuffer(p, np.uint8).reshape(-1, 96, 54, 3).astype(np.float32); d = np.zeros(len(v)); d[1:] = np.abs(v[1:] - v[:-1]).mean((1, 2, 3)); h = np.stack([np.stack([np.histogram(q[..., c], 16, (0, 256))[0] for c in range(3)]).ravel() for q in v]).astype(float); H = np.zeros(len(v)); H[1:] = np.abs(h[1:] - h[:-1]).sum(1) / (54 * 96 * 6); return d, H, v
def norm_words(s):
    s = re.sub(r"[^a-z0-9' ]", ' ', s.lower().replace('\u2019', "'").replace('-', ' ')); M = {'29': 'twenty nine', '3': 'three', 'ok': 'okay', "it's": 'it is', 'yep': 'yeah', 'mmm': 'mm', 'hmm': 'mm', "'s": ''}; o = []
    for w in s.split(): o += M.get(w, w).split()
    return [re.sub(r'(.)\1{2,}', r'\1', w).strip("'") for w in o]
def wer(r, h):
    D = np.arange(len(h) + 1)
    for i, a in enumerate(r, 1):
        P = D.copy(); D[0] = i
        for j, b in enumerate(h, 1): D[j] = min(P[j] + 1, D[j - 1] + 1, P[j - 1] + (a != b))
    return D[-1] / max(1, len(r))
def main(a):
    OUT = f'{HERE}/out/{os.path.basename(os.path.abspath(a.ep))}'
    ep = Episode(a.ep, a.timings); C = json.load(open(a.cues or f'{a.ep}/cues.json')); P = probe(a.mp4); vs = next((s for s in P['streams'] if s['codec_type'] == 'video'), None); au = next((s for s in P['streams'] if s['codec_type'] == 'audio'), None)
    if not au: row('audio stream', False, 'missing', '', sev='P0'); return
    if vs:
        o = (float(au.get('start_time', 0)) - float(vs.get('start_time', 0))) * 1000; row('stream start offset (audio-video)', abs(o) <= 33.4, f'{o:+.1f} ms', '<= 33 ms', sev=level(abs(o) / 1000, Y['voice_s']))
        wh = [vs['width'], vs['height']]; want = CFG['render']['size']; row('picture size', wh == want or (None if a.small and abs(wh[0] / wh[1] - want[0] / want[1]) < .01 else False), f'{wh[0]}x{wh[1]}', f'{want[0]}x{want[1]}', '' if wh == want else 'small test version (--small)' if a.small else 'not the size for release; a test version needs --small')
        vd = float(vs.get('duration') or P['format']['duration']); ad = float(au.get('duration') or P['format']['duration']); row('duration audio vs video', abs(vd - ad) <= .067, f'{vd:.3f} / {ad:.3f} s', '<= 67 ms', sev=level(abs(vd - ad), Y['voice_s'])); row('duration vs timings', abs(vd - ep.dur) <= .067, f'{vd:.3f} / {ep.dur:.3f} s', '<= 67 ms', sev=level(abs(vd - ep.dur), Y['voice_s'])); fr = vs.get('avg_frame_rate'); row('frame rate', fr == '30/1', fr, '30/1')
    if C['timings'] != ep.timings_file or abs(C['dur'] - ep.dur) > .01: row('mix built on current timings', False, C['timings'], ep.timings_file, 'run mix.py again')
    elif ep.draft: row('mix built on real timings', None if a.draft_ok else False, ep.timings_file, 'timings.json', 'placeholder voice')
    else: row('mix built on current timings', True, C['timings'], ep.timings_file)
    x = audio(a.mp4); mono = x.mean(1); same = False; G = 0.; mf = f'{a.ep}/mix.wav'
    if os.path.exists(mf):                                                      # every effect was placed by sample number in mix.wav; so the file must carry exactly that mix. First near its place, then up to 2.5 s away
        mw = load48(mf); mw = mw.mean(1) if mw.ndim == 2 else mw; at = np.arange(1, ep.dur - 4, 10); g = [ncc(mono, mw[N(q):N(q + 3)], q, .1) for q in at]
        if min(r for _, r in g) < .97: g = [ncc(mono, mw[N(q):N(q + 3)], q, 2.5) for q in at]
        G = float(np.median([k for k, _ in g])); whole = min(r for _, r in g) > .97 and max(abs(k - G) for k, _ in g) < .002; same = whole; late = f'whole soundtrack {G:+.2f} s' if whole and abs(G) > .002 else ''
        row('soundtrack in the file = our mix', whole and abs(G) < .002, f'{len(g)} places, max {max(abs(k) for k, _ in g) * 1000:.2f} ms, r min {min(r for _, r in g):.3f}', '<= 2 ms, r >= .97', late, sev=min(level(abs(G), Y['voice_s']), level(abs(G), Y['effect_s'])) if whole else 'P1')
        if whole and abs(G) > .002: x = np.pad(x, ((max(0, N(-G)), 0), (0, 0)))[max(0, N(G)):]; x = np.pad(x, ((0, max(0, N(ep.dur) - len(x))), (0, 0))); mono = x.mean(1)      # one cause, one finding: everything below is measured on the soundtrack put back in place
        else: G = 0.
    raw = load48(C['voice']); B = lambda y: bp(y, 150, 4500); xb = B(mono); rb = B(np.pad(raw, (0, SR)))
    # 1. voice: every line of the original voice recording is searched in the final soundtrack
    off = []; bad = []
    for l in ep.lines:
        t = rb[N(l['start']):N(l['end'])]; lag, r = ncc(xb, t, l['start'])
        if r < .6: lag, r = max((lag, r), ncc(xb, t, l['start'], 2.5), key=lambda v: v[1] - (v[0] != lag) * .1)      # not near its place: look further away
        lag += G; off.append((l['id'], lag * 1000, r)); bad += [f"{l['id']} {lag*1000:+.0f}ms r={r:.2f}"] if abs(lag) > F or r < .35 else []
    row('voice position per line (cross-corr.)', not bad, f"max {max(abs(o[1]) for o in off):.1f} ms, r min {min(o[2] for o in off):.2f}", '<= 33 ms, r >= .35', '; '.join(bad), sev=min(level(max(abs(o[1]) for o in off) / 1000, Y['voice_s']), 'P1' if min(o[2] for o in off) < .35 else 'P3'))
    import hashlib; from fix_words import islands, dips; fixed = ep.t.get('words_fixed') == hashlib.md5(open(C['voice'], 'rb').read()).hexdigest()[:12]; row('word times measured on this voice', fixed or (None if ep.draft else False), 'yes' if fixed else 'no', 'yes', '' if fixed else 'run fix_words.py (build.sh does it)', sev='P2'); on = []
    for l in ep.lines:                                                           # do the caption words start where the voice really starts?
        y = raw[N(l['start']):N(l['end'])]; I = islands(y); O = [p for p, _ in I] + dips(y); W = ep.words.get(l['id'], [])
        for i, w in enumerate(W):
            t = w['start'] - l['start']; prev = W[i - 1]['end'] - l['start'] if i else -1
            if i == 0 or t - prev > .06: d = min(O, key=lambda p: abs(p - t)) - t if O else 9; on.append((f"{l['id']}:{w['w']}", -d * 1000))
    late = [f'{i} {o:+.0f}ms' for i, o in on if abs(o) > 60]; row('caption words vs voice onsets (after pauses)', len(late) <= max(1, .05 * len(on)), f"{len(on)} words, median {np.median([o for _, o in on]):+.0f} ms, p95 {np.percentile([abs(o) for _, o in on], 95):.0f} ms", '<= 60 ms for 95 %', '; '.join(late[:8]), sev=level(np.percentile([abs(o) for _, o in on], 95) / 1000, Y['caption_s']))
    _v, _sr = sf.read(f'{a.ep}/voice/voice.wav', dtype='float32'); _T = json.load(open(f'{a.ep}/timings.json', encoding='utf8')); _h = _sr // 100
    _e = 20 * np.log10(np.sqrt(np.mean(_v[:len(_v) // _h * _h].reshape(-1, _h) ** 2, 1)) + 1e-7); _w = np.zeros(len(_e), bool)
    for q in _T['words']: _w[max(0, int(q['start'] * 100) - 6): int(q['end'] * 100) + 14] = True
    _bad, _r = [], 0
    for k, on_ in enumerate(np.append((_e > -20) & ~_w, False)):
        if on_: _r += 1
        else:
            if _r >= 15: _bad.append(f'{(k - _r) / 100:.2f}-{k / 100:.2f}s')
            _r = 0
    row('loud voice always has a word on it', not _bad, f'{len(_bad)} stretches', '0', ' '.join(_bad[:6]), sev='P2')
    # 2. effects: each rendered cue is searched in the final soundtrack minus the voice/music stems? no: directly in the final mix; quiet ones are searched in the sfx stem
    st = f'{OUT}/stem_sfx.wav'; S = sf.read(st)[0].mean(1) if os.path.exists(st) else None; bad = []; mk = []; n = [0, 0, 0]; mx = 0; Q = None
    if S is not None:                                                           # final soundtrack minus voice, music and ambience = the effects as they really are in the MP4
        Q = np.pad(mono, (0, len(S)))[:len(S)].copy()
        for k in ('voice', 'music', 'amb'): Q -= sf.read(f'{OUT}/stem_{k}.wav')[0].mean(1)
        if same: Q = S.astype(float).copy()                                     # proven above: the file carries this mix sample by sample, so measure on the clean effects track
    for v in C['events']:
        t, h = sfx.make(v['cue'], v['variant'], v['dur']); t = t.mean(1) if t.ndim == 2 else t; t = t[:N(.6)] if v['cue'] != 'riser' else t[-N(.8):]; t0 = v['t'] - (0 if v['cue'] == 'riser' else h) + (v['len'] - len(t) / SR if v['cue'] == 'riser' else 0)
        if t0 < 0: t = t[N(-t0):]; t0 = 0
        t = t[:max(1, N(ep.dur - t0))]
        if len(t) < N(.03): continue
        lag, r = ncc(mono, t, t0, .12); w = 0
        if r < .5 and Q is not None:
            l2, r2 = ncc(Q, t, t0, .12); lag, r, w = (l2, r2, 1) if r2 > r or same else (lag, r, w)      # under .5 the full mix only matches the voice by chance
        near = abs(lag) > F and any(e is not v and abs(e['t'] - v['t'] - lag) < .025 for e in C['events'])                  # the filter has locked onto another effect that is planned exactly there: this one is covered, not misplaced
        if r < .25 or near: n[2] += 1; mk.append(f"{v['cue']}@{v['t']:.1f}"); continue
        n[w] += 1
        mx = max(mx, abs(lag)); bad += [f"{v['cue']}@{v['t']:.2f} {lag*1000:+.0f}ms"] if abs(lag) > F else []
    row('SFX position (matched filter)', False if bad else True if n[2] <= .15 * len(C['events']) else None, f'{len(C["events"])} cues, max {mx*1000:.1f} ms ({n[0]} found directly, {n[1]} after removing voice+music, {n[2]} masked)', '<= 33 ms', '; '.join(bad) or ('masked: ' + ' '.join(mk) if mk else ''), sev=level(mx, Y['effect_s']))
    d = [(v['cue'], v['t'], v['visual_t'] - v['t'] - (v['dur'] if v['cue'] in ('riser', 'grow_rise', 'grow_rise_np') else 0)) for v in C['events'] if v.get('visual_t') is not None]; bad = [f'{c}@{t:.2f} {o*1000:+.0f}ms' for c, t, o in d if abs(o) > .067]
    far = [b for (c, t, o), b in zip([q for q in d if abs(q[2]) > .067], bad) if abs(o) > .15]; row('SFX vs visual event (from shots.json)', False if far else None if bad else True, f'{len(d)} linked, max {max([abs(o) for *_, o in d] or [0])*1000:.0f} ms', '<= 67 ms', '; '.join(bad), sev=level(max([abs(o) for *_, o in d] or [0]), Y['effect_s']))
    s_ = f'{HERE}/sheets/{os.path.basename(os.path.abspath(a.ep))}.json'; sh_ = json.load(open(s_, encoding='utf8')) if os.path.exists(s_) else {}
    fresh = {(e['cue'], e['t']) for e in collect(Episode(a.ep, a.timings), sh_)}; old = {(e['cue'], e['t']) for e in C['events']}; row('cues.json matches current shots.json', fresh == old, f'{len(old - fresh)} stale / {len(fresh - old)} missing', '0', '' if fresh == old else 'shots changed: run mix.py again')
    # 3. picture: cuts and scale snaps
    if vs and not a.no_video and ep.shots:
        D, H, V = cuts_video(a.mp4); nf = len(D); miss = []; late = []; o = []; cf = [int(np.ceil(q['t0'] * 30 - 1e-6)) for q in ep.shots[1:]]
        for q, k in zip(ep.shots[1:], cf):
            i, j = max(2, k - 4), min(nf - 1, k + 5)
            if j <= i: continue
            loc = np.median(D[max(1, k - 9):min(nf, k + 10)]); m_ = i + int(np.argmax(D[i:j] * (.3 + H[i:j]))); 
            if D[m_] < max(2.2, 1.8 * loc): miss.append(q['id']); continue
            o.append(m_ - k); late += [f"{q['id']} {m_-k:+d}f"] if abs(m_ - k) > 1 else []
        row('cuts in picture vs shots.json', not late and len(miss) <= max(1, .1 * len(cf)), f'{len(o)}/{len(cf)} found, max {max(map(abs, o or [0]))} frames', '<= 1 frame', ('late: ' + ' '.join(late) if late else '') + (' unclear: ' + ' '.join(miss) if miss else ''), sev=min(level(max(map(abs, o or [0])) / 30, Y['voice_s']), 'P0' if len(miss) > .5 * len(cf) else 'P1' if len(miss) > .25 * len(cf) else 'P2'))
        run = best = at = 0
        for i, d in enumerate(D[1:], 1):                                          # our engine never stands perfectly still (breathing, light): longest run in finished videos = 1 frame
            run = run + 1 if d < .05 else 0
            if run > best: best, at = run, i
        row('picture never frozen', best < 20, f'{best / 30:.2f} s' + (f' until {at / 30:.1f} s' if best >= 20 else ''), '< 0.7 s', sev='P0' if best >= 45 else 'P1')
        vis = []; 
        for r in visual_scale(ep):
            if abs(r['v1'] - r['v0']) < .12: continue
            k0, k1 = int(r['t0'] * 30), int(np.ceil(r['t1'] * 30)) + 1
            if k1 >= nf or any(abs(c - k0) < 3 for c in cf) or k0 < 4: continue
            pre = np.median(D[max(1, k0 - 6):k0]); vis.append((r['actor'], r['shot'], D[k0 + 1:k1 + 1].max() / max(pre, .05)))
        if vis: weak = [f'{i}/{s} x{g:.1f}' for i, s, g in vis if g < 1.3]; row('picture moves at each size change', None if weak else True, f'{len(vis)-len(weak)}/{len(vis)} clear', 'motion x1.3', '; '.join(weak))
        black = [i for i in range(len(V)) if V[i].mean() < 4]; row('no black frames', not black, len(black), '0')
    # 4. lips
    lf = f'{a.ep}/lipsync.json'
    if os.path.exists(lf):
        L = json.load(open(lf)); ls = []; bad = []
        for l in ep.lines:
            if l['speaker'] == 'narrator' or l['speaker'] not in L: continue
            tr = np.array(L[l['speaker']]); t = np.arange(l['start'] - .3, l['end'] + .3, F); m_ = np.interp(t, tr[:, 0], tr[:, 1], 0, 0); fine = np.arange(-6, 7); e = np.array([rms(xb[max(0, N(q)):N(q + F)]) if q >= 0 and N(q) < len(xb) - 10 else 0 for q in np.arange(l['start'] - .3 - 6 * F, l['end'] + .3 + 6.5 * F, F)]); e = np.minimum(e / (np.percentile(e, 90) + 1e-9), 1.2) ** .75
            c = [np.corrcoef(m_, e[6 + k:6 + k + len(m_)])[0, 1] if len(e[6 + k:6 + k + len(m_)]) == len(m_) else -1 for k in fine]; k = int(np.argmax(c)); ls.append((l['id'], int(fine[k]), c[6])); k = 6 if c[k] - c[6] < .06 else k; ls[-1] = (l['id'], int(fine[k]), c[6]); ok_ = edges(L[l['speaker']], raw.mean(1) if raw.ndim == 2 else raw, l); bad += [f"{l['id']} lag {fine[k]:+d}f r={c[6]:.2f}"] if c[6] < .5 or (abs(fine[k]) > 1 and c[6] < .78 and not ok_) else []      # a long flat vowel has no clear peak: r >= .78 at zero lag is good enough
        sp = sum(1 for l in ep.lines if l['speaker'] != 'narrator'); mlag = max([abs(q[1]) for q in ls] or [0]) / 30; row('mouth curve vs final audio', not bad and len(ls) == sp, f"{len(ls)}/{sp} lines, r mean {np.mean([q[2] for q in ls]):.2f}, max lag {max(abs(q[1]) for q in ls)} f", '<= 1 frame (or r >= .78 at zero lag), r >= .5', '; '.join(bad), sev='P1' if len(ls) != sp else level(mlag, Y['mouth_s']))
        xf = f'{a.ep}/mouth_extra.json'; XT = json.load(open(xf)) if os.path.exists(xf) else []      # replayed lines and words said into the camera
        leak = [f'{c}' for c, tr in L.items() if max([v for t, v in tr if not any(w == c and p - .1 <= t <= q + .12 for w, p, q in XT) and not any(l['speaker'] == c and l['start'] - .1 <= t <= l['end'] + .12 for l in ep.lines)] or [0]) > .02]; row('mouth shut when not speaking', not leak, 'ok' if not leak else ','.join(leak), '0', sev='P2')
    # 5. loudness
    I, TP = lufs(x), true_peak_db(x); r = ff('ffmpeg', '-hide_banner', '-nostats', '-i', a.mp4, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr; m_ = re.findall(r'I:\s+(-?[\d.]+) LUFS', r); p_ = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', r); lra = re.findall(r'LRA:\s+([\d.]+) LU', r); I2, T2 = float(m_[-1]) if m_ else I, float(p_[-1]) if p_ else TP
    row('integrated loudness (ffmpeg ebur128)', abs(I2 - AU['lufs']) <= AU['lufs_tol'], f'{I2:.1f} LUFS (own meter {I:.1f}), LRA {lra[-1] if lra else "?"}', '-14 +-1', sev='P1' if abs(I2 - AU['lufs']) > 4 else 'P2'); row('true peak after AAC', max(T2, TP) <= AU['true_peak'], f'{max(T2, TP):.2f} dBTP', '<= -1.0 (mix.wav <= -1.5)', sev='P1' if max(T2, TP) > .5 else 'P2'); full = int((np.abs(x) > .999).sum()); row('clipped samples', full == 0, full, '0', sev='P1' if full > 50 else 'P2'); lr = todb(rms(x[:, 0])) - todb(rms(x[:, 1])); row('left/right balance', abs(lr) < 1.5, f'{lr:+.1f} dB', '< 1.5 dB', sev='P2'); lowm = lufs(np.repeat(mono[:, None], 2, 1)); row('mono fold-down loss', I - lowm < 1.5, f'{I-lowm:.1f} dB', '< 1.5 dB', sev='P2')
    sv = [f'{OUT}/stem_{k}.wav' for k in ('voice', 'music', 'sfx', 'amb')]
    if all(map(os.path.exists, sv)):
        v, m2, s2, a2 = [sf.read(f)[0] for f in sv]; bg = m2 + s2 + a2; sb = lambda y: bp(y.mean(1), 300, 4000); vb, bb = sb(v), sb(bg); R = [(l['id'], band_ratio(vb, bb, l)) for l in ep.lines]; low = [f'{i} {q:.1f}' for i, q in R if q < 8]; row('speech over background, per line (300-4000 Hz)', not low, f'min {min(q for _, q in R):.1f}, median {np.median([q for _, q in R]):.1f} dB', '>= 8 dB', '; '.join(low), sev='P1' if min(q for _, q in R) < AU['speech_over_bed_must'] else 'P2')
        sil = [round(todb(rms(x[N(q["t0"] + .15):N(q["t1"] - .1)])) - todb(rms(x)), 1) for q in C.get('silences', []) if q['t1'] - q['t0'] > .5]; 
        lv = [lufs(v[N(l['start']):N(l['end'])], False) for l in ep.lines]; row('loud/quiet contrast between lines', None if np.ptp(lv) < 6 else True, f'range {np.ptp(lv):.1f} dB', '>= 6 dB')
        i = N(.0); gaps = np.array([rms(mono[k:k + N(.05)]) for k in range(0, len(mono) - N(.05), N(.05))]); dead = float((gaps < 10 ** (-60 / 20)).mean() * 100); row('accidental dead silence', dead < 2, f'{dead:.1f} % below -60 dBFS', '< 2 %', sev='P2')
    # 6. can a machine still understand every word?
    if not a.no_asr:
        try:
            sys.path.insert(0, f'{HERE}/../voice'); import speech; ref = norm_words(' '.join(l['text'] for l in ep.lines)); T_ = lambda y: norm_words(speech.text(y, SR)); h = T_(mono); W = wer(ref, h); W0 = wer(ref, T_(raw)) if not a.fast_asr else None
            row('words understood in final mix (speech recognition)', W <= max(.15, (W0 or 0) + .05), f'word error {W*100:.0f} %' + (f' (dry voice alone {W0*100:.0f} %)' if W0 is not None else ''), '<= 15 % or dry + 5', sev='P0' if W > .4 else 'P1')
            if a.verbose: print('HEARD:', ' '.join(h))
        except Exception as e_: row('words understood in final mix (speech recognition)', False, 'NOT CHECKED', 'must run (studio/setup.sh)', str(e_)[:90])
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mp4'); p.add_argument('ep'); [p.add_argument('--' + k) for k in ('timings', 'cues', 'json')]; [p.add_argument('--' + k, action='store_true') for k in ('no-asr', 'no-video', 'draft-ok', 'fast-asr', 'verbose', 'small')]; a = p.parse_args(); polite(); main(a)
    w = max(len(r[0]) for r in ROWS)
    for n, s, v, l, i in ROWS: print(f'{s:4s}  {n:{w}s}  {v}   [{l}]' + (f'\n      {"":{w}s}  -> {i}' if i else ''))
    c = {k: sum(r[1] == k for r in ROWS) for k in ('PASS', 'P0', 'P1', 'P2', 'P3')}; f = c['P0'] + c['P1']; print(f"\nRESULT: {'FAIL' if f else 'PASS'}  ({c['PASS']} pass, " + ', '.join(f'{c[k]} {k}' for k in ('P0', 'P1', 'P2', 'P3')) + ')' + (' TEST ONLY, not a release check: ' + ' '.join(k for k in ('no-asr', 'no-video', 'draft-ok', 'small') if getattr(a, k.replace('-', '_'))) if a.no_asr or a.no_video or a.draft_ok or a.small else ''))
    if a.json: json.dump(dict(result='FAIL' if f else 'PASS', count=c, rows=ROWS), open(a.json, 'w'), indent=1, default=str)
    sys.exit(1 if f else 0)
