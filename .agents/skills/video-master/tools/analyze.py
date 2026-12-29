#!/usr/bin/env python3
"""Measure a story video: a reference to learn from, or our own finished export.
  RSM=~/.rsm; $RSM/venv/bin/python -I analyze.py VIDEO.mp4 OUTDIR            all measurements, transcript, picture sheets
  ... analyze.py VIDEO.mp4 OUTDIR --check                                    also PASS / LOOK against bands.json (our export: file format, black or frozen pictures, pace, mix, cuts, light)
  ... analyze.py VIDEO.mp4 OUTDIR --events events.json [--fx effects.wav]                       sync test: [{"t":12.34,"what":"splash"}, ...]  t = first frame where the contact is visible
  ... analyze.py VIDEO.mp4 OUTDIR --sheet START END STEP                     only a dense picture sheet of one passage
About 1 minute for a 2 minute video. It measures. It does not judge story, acting or taste, and it cannot hear."""
import sys, os, re, json, argparse, subprocess as sp, concurrent.futures as cf
import numpy as np
HOME = os.environ.get('RSM_HOME', os.path.expanduser('~/.rsm')); M = HOME + '/models'; HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- the five independent jobs ----------
def job_words(v, o):
    import sherpa_onnx, librosa
    p = M + '/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
    r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=p + 'encoder.int8.onnx', decoder=p + 'decoder.int8.onnx', joiner=p + 'joiner.int8.onnx', tokens=p + 'tokens.txt', model_type='nemo_transducer', num_threads=1)
    y, _ = librosa.load(o + '/mix.wav', sr=16000); L = len(y) / 16000; W = []; t0 = 0; step, ov = 24, 3
    while t0 < L:
        s = r.create_stream(); s.accept_waveform(16000, y[int(t0 * 16000):int((t0 + step + ov) * 16000)]); r.decode_stream(s); R = s.result; ws = []; cur = None
        D = list(getattr(R, 'durations', None) or [.08] * len(R.tokens))
        for tok, ts, d in zip(R.tokens, R.timestamps, D):
            if tok[:1] in ' \u2581' or cur is None: cur = [tok.strip(' \u2581'), t0 + ts, t0 + ts + max(d, .06)]; ws.append(cur)
            else: cur[0] += tok; cur[2] = t0 + ts + max(d, .06)
        lo, hi = t0 + (ov / 2 if t0 else 0), t0 + step + ov / 2; W += [w for w in ws if lo <= w[1] < hi]; t0 += step
    json.dump([[w, round(a, 2), round(b, 2)] for w, a, b in W], open(o + '/words.json', 'w'))
def job_split(v, o):
    import sherpa_onnx, soundfile as sf
    p = M + '/sherpa-onnx-spleeter-2stems-fp16/'
    c = sherpa_onnx.OfflineSourceSeparationConfig(model=sherpa_onnx.OfflineSourceSeparationModelConfig(spleeter=sherpa_onnx.OfflineSourceSeparationSpleeterModelConfig(vocals=p + 'vocals.fp16.onnx', accompaniment=p + 'accompaniment.fp16.onnx'), num_threads=1))
    y, sr = sf.read(o + '/mix.wav', dtype='float32', always_2d=True); y = np.ascontiguousarray((np.repeat(y, 2, 1) if y.shape[1] == 1 else y[:, :2]).T)
    r = sherpa_onnx.OfflineSourceSeparation(c).process(sample_rate=sr, samples=y)
    for n, s in zip(('voice', 'back'), r.stems): sf.write(f'{o}/{n}.wav', np.array(s.data).T, r.sample_rate)
def job_shots(v, o):
    from scenedetect import detect, AdaptiveDetector
    a = [(s.seconds, e.seconds) for s, e in detect(v, AdaptiveDetector(min_scene_len=5))]
    json.dump(a or [(0, dur_of(v))], open(o + '/shots.json', 'w'))

def dur_of(v): return float(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
def sentences(W):
    S = []; c = []
    for w in W:
        c.append(w)
        if w[0][-1:] in '.?!': S.append(c); c = []
    return S + ([c] if c else [])
def sheet(v, out, times, cols, width, per, labels=None):
    import cv2; from PIL import Image, ImageDraw
    cap = cv2.VideoCapture(v); fps = cap.get(5); F = []
    for i, t in enumerate(times):
        cap.set(1, int(t * fps)); ok, f = cap.read()
        if not ok: continue
        im = Image.fromarray(cv2.cvtColor(cv2.resize(f, (width, int(width * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im); l = labels[i] if labels else f'{t:.2f}s'
        d.rectangle([0, 0, 7 * len(l) + 6, 14], fill=(0, 0, 0)); d.text((3, 1), l, fill=(255, 255, 0)); F.append(im)
    n = 0
    for p in range(0, len(F), per):
        c = F[p:p + per]; w, h = c[0].size; S = Image.new('RGB', (cols * (w + 4), -(-len(c) // cols) * (h + 4)), (40, 40, 40))
        for i, im in enumerate(c): S.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
        n += 1; S.save(f'{out}_{n}.jpg', quality=85); print('sheet', f'{out}_{n}.jpg')

# ---------- picture: exposure and camera, one process per half ----------
def job_picture(a):
    import cv2
    v, sh = a; cap = cv2.VideoCapture(v); fps = cap.get(5); R = []
    for s, e in sh:
        g = []
        for q in (0, .5, 1):
            cap.set(1, int(np.clip((s + (e - s) * q) * fps, s * fps + 2, max(s * fps + 2, e * fps - 3)))); ok, f = cap.read()
            if ok: g.append(cv2.resize(f, (int(360 * f.shape[1] / f.shape[0]), 360)))
        if not g: continue
        L = cv2.cvtColor(g[len(g) // 2], cv2.COLOR_BGR2GRAY) / 255; r = dict(t=round(s, 2), len=round(e - s, 2), bright=float(np.median(L)), burnt=float((L > .97).mean()), zoom=None, pan=None)
        if len(g) == 3:
            A, B = [cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (g[0], g[-1])]; o = cv2.ORB_create(900); k1, d1 = o.detectAndCompute(A, None); k2, d2 = o.detectAndCompute(B, None)
            if d1 is not None and d2 is not None:
                m = cv2.BFMatcher(cv2.NORM_HAMMING, True).match(d1, d2)
                if len(m) > 12:
                    X, inl = cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in m]), np.float32([k2[x.trainIdx].pt for x in m]), ransacReprojThreshold=4)
                    if X is not None and inl.sum() >= 12:
                        w, h = A.shape[1], A.shape[0]; c = X @ np.array([w / 2, h / 2, 1]); r['zoom'] = round(float(np.hypot(X[0, 0], X[1, 0])), 3); r['pan'] = round(float(np.hypot(c[0] - w / 2, c[1] - h / 2) / w), 3)
        R.append(r)
    return R

def sound(v, o, W, sh, P):
    import soundfile as sf, librosa, parselmouth, pyloudnorm as pl, sherpa_onnx
    st, sr = sf.read(o + '/mix.wav', always_2d=True); vo, _ = sf.read(o + '/voice.wav'); ac, _ = sf.read(o + '/back.wav'); n = min(len(st), len(vo), len(ac)); st, vo, ac = st[:n], vo[:n], ac[:n]; dur = n / sr
    S = sentences(W); m = vo.mean(1); hop = int(.02 * sr); db = 20 * np.log10(np.sqrt([np.mean(m[k:k + hop] ** 2) + 1e-12 for k in range(0, n - hop, hop)])); thr = np.percentile(db, 95) - 28; on = db > thr
    gaps = []; c = 0
    for k, x in enumerate(on):
        if not x: c += 1
        else:
            if c * .02 >= .6: gaps.append([round((k - c) * .02, 1), round(c * .02, 1)])
            c = 0
    pt = parselmouth.Sound(m, sr).to_pitch_ac(time_step=.01, pitch_floor=75, pitch_ceiling=500, voicing_threshold=.55); f = pt.selected_array['frequency']; t = pt.xs(); st_ = 12 * np.log2(np.where(f > 0, f, np.nan) / 100); av = st_[~np.isnan(st_)]
    ex = sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=M + '/spk.onnx', num_threads=1)); y = librosa.resample(m.astype(np.float32), orig_sr=sr, target_sr=16000); E = []; L = []
    for s in S:
        a, b = s[0][1], s[-1][2]; q = st_[(t >= a) & (t < b)]; q = q[~np.isnan(q)]; g = db[int(a / .02):int(b / .02)]; g = g[g > thr]; x = ac[int(a * sr):int(b * sr)]
        vb = 10 * np.log10(np.mean(10 ** (g / 10))) if len(g) else -99; ab = 10 * np.log10(np.mean(x ** 2) + 1e-12) if len(x) else -99
        z = ex.create_stream(); u = y[int(a * 16000):int(b * 16000)]; z.accept_waveform(16000, np.pad(u, (0, max(0, 8000 - len(u))))); z.input_finished(); e = np.array(ex.compute(z)); E.append(e / np.linalg.norm(e))
        L.append(dict(t=a, end=b, wps=round(len(s) / max(.2, b - a), 1), hz=int(100 * 2 ** (np.median(q) / 12)) if len(q) > 5 else None, spread=round(float(q.std()), 1) if len(q) > 5 else None, db=round(float(vb), 1), over=round(float(vb - ab), 1), text=' '.join(w[0] for w in s)))
    if L:
        lg = [i for i, l in enumerate(L) if l['end'] - l['t'] > 1.2] or range(len(L)); r = np.array(E)[list(lg)].mean(0); r /= np.linalg.norm(r)
        for l, e in zip(L, E): l['main_voice'] = round(float(e @ r), 2)
    me = pl.Meter(sr); eb = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', o + '/mix.wav', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; tp = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', eb)[-1]); lufs = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', eb)[-1])
    cut = [a for a, _ in sh][1:]; ss = np.array([s[0][1] for s in S] or [0]); d = np.array([ss[np.argmin(abs(ss - c))] - c for c in cut]) if cut else np.array([]); near = d[abs(d) <= .4]
    third = lambda f_: [f_(dur * j / 6, dur * (j + 1) / 6) for j in range(6)]
    P.update(words=len(W), wps=round(len(W) / dur, 2), wps_by_sixth=third(lambda a, b: round(sum(a <= w[1] < b for w in W) / (b - a), 1)), sentence_words=round(float(np.mean([len(s) for s in S] or [0])), 1), voice_share=round(float(on.mean()), 2), pauses_over_600ms=gaps,
        pitch_median_hz=int(100 * 2 ** (np.median(av) / 12)) if len(av) else None, pitch_spread_st=round(float(av.std()), 1) if len(av) else None, line_pitch_range_hz=[min([l['hz'] for l in L if l['hz']] or [0]), max([l['hz'] for l in L if l['hz']] or [0])], line_loudness_range_db=round(float(np.percentile([l['db'] for l in L], 95) - np.percentile([l['db'] for l in L], 5)), 1) if L else None,
        lines_in_other_voices=sum(l['main_voice'] < .35 and l['end'] - l['t'] > .6 for l in L), voice_over_background_db=[round(float(np.median([l['over'] for l in L])), 1), min(l['over'] for l in L)] if L else None, lufs=lufs, true_peak_db=tp,
        loudness_3s=[round(float(x), 1) for x in (lambda q: (min(q), max(q)))([me.integrated_loudness(st[int(k * sr):int((k + 3) * sr)]) for k in range(0, max(1, int(dur) - 3))])], background_db_per_5s=[int(10 * np.log10(np.mean(ac[int(k * sr):int((k + 5) * sr)] ** 2) + 1e-12)) for k in range(0, max(1, int(dur) - 4), 5)],
        cut_before_line_ms=int(np.median(near) * 1000) if len(near) else None, cuts_near_line_start=round(float((abs(d) <= .25).mean()), 2) if len(d) else None)
    json.dump(L, open(o + '/lines.json', 'w'), indent=0); return L

def lag_of(fx, mix, sr):
    """where the effects track really sits in the exported sound (ms), in the first and the last half: shows an offset and a drift"""
    from scipy.signal import fftconvolve, butter, sosfilt
    q = butter(2, 400, 'hp', fs=sr, output='sos'); fx, mix = sosfilt(q, fx), sosfilt(q, mix); n = min(len(fx), len(mix)); w = int(8 * sr); m = int(.3 * sr); r = []
    for lo, hi in ((0, n // 2), (n // 2, n)):
        c = [i for i in range(max(lo, m), max(lo, m) + max(1, hi - w - m - max(lo, m)), sr)]; i = max(c, key=lambda i: float((fx[i:i + w] ** 2).sum())); t = fx[i:i + w]; x = mix[i - m:i + len(t) + m]
        r.append((int(np.argmax(fftconvolve(x, t[::-1], 'valid'))) - m) / sr * 1000)
    return r
def events(v, o, ev, fxf=None):
    """sound jump nearest to each contact frame. t = the first frame in which the contact is VISIBLE (find it with --sheet), not the planned time"""
    import soundfile as sf; from scipy.signal import butter, sosfiltfilt
    y, sr = sf.read(fxf or o + '/back.wav', dtype='float32'); y = y.mean(1) if y.ndim > 1 else y; shift = 0.
    if fxf:
        import librosa
        mix, _ = librosa.load(o + '/mix.wav', sr=sr); g = lag_of(y, mix, sr); shift = float(np.mean(g)) / 1000; print(f'effects track sits {g[0]:+.1f} ms (first half) and {g[1]:+.1f} ms (second half) in the exported file' + ('   LOOK: it drifts, wrong sample or frame rate?' if abs(g[0] - g[1]) > 10 else ''))
    F = [np.sqrt(np.convolve(sosfiltfilt(butter(2, (lo, hi), 'bp', fs=sr, output='sos'), y) ** 2, np.ones(int(.003 * sr)) / int(.003 * sr), 'same'))[::sr // 1000] for lo, hi in ((60, 400), (400, 2000), (2000, min(9000, sr * .45)))]; st = (sr // 1000) / sr
    E = 20 * np.log10(np.stack(F, 1) + 1e-4); n = len(E); cs = np.vstack([np.zeros(3), np.cumsum(E, 0)]); av = lambda i, j: (cs[j] - cs[i]) / (j - i)
    I = np.arange(40, n - 40, 2); up = np.array([np.clip(av(i, i + 25) - av(i - 30, i - 3), 0, 40).mean() for i in I]); pk = [k for k in range(8, len(I) - 8) if up[k] >= 6 and up[k] == up[max(0, k - 20):k + 21].max()]; T = []
    for k in pk:                                                                                               # exact start: where the level first passes half of the jump
        i = I[k]; lo, hi = av(i - 30, i - 3), av(i, i + 25); b = int(np.argmax(hi - lo)); z = np.where(E[i - 25:i + 30, b] >= (lo[b] + hi[b]) / 2)[0]; T.append((i - 25 + (z[0] if len(z) else 25)) * st + shift)
    T = np.array(T); J = up[pk] if len(pk) else np.array([])
    near = lambda t: (lambda c: c[np.argmax(J[c])] if len(c) else None)(np.where((T >= t - .1) & (T <= t + .15))[0]); good = lambda t: (lambda i: i is not None and -20 <= (T[i] - t) * 1000 <= 50)(near(t))
    hits = miss = 0
    for e in ev:
        i = near(e['t'])
        if i is None: miss += 1; print(f"{e['t']:7.2f} {e['what']:<24} NO SOUND starts within -100..+150 ms"); continue
        d = (T[i] - e['t']) * 1000; ok = -20 <= d <= 50; hits += ok; print(f"{e['t']:7.2f} {e['what']:<24} sound {d:+5.0f} ms after the picture, jump {J[i]:4.1f} dB  {'ok' if ok else 'LOOK'}")
    c = np.mean([good(t) for t in np.arange(1, n * st - 1, .1)]); print(f'{hits} of {len(ev)} inside -20..+50 ms, {miss} without a sound. A random moment of this film passes {c:.0%} of the time' + ('.' if c < .15 else ': too busy to prove anything. Give the effects track with --fx.'))

def check(P):
    B = json.load(open(HERE + '/bands.json')); bad = 0; print('\n--- against our bands (LOOK = check it, not automatically wrong) ---')
    get = lambda k: (lambda x: x[int(k.split('.')[1])] if '.' in k and x is not None else x)(P.get(k.split('.')[0]))
    for k, (lo, hi, why) in B.items():
        x = get(k)
        if x is None: print(f'n/a   {k}'); continue
        if lo == '=': ok = x == hi; bad += not ok; print(f"{'PASS ' if ok else 'LOOK '} {k:<30} {x!s:<8} want {hi}   {'' if ok else why}"); continue
        ok = (lo is None or x >= lo) and (hi is None or x <= hi); bad += not ok; print(f"{'PASS ' if ok else 'LOOK '} {k:<30} {x:<8} want {lo if lo is not None else '-'} to {hi if hi is not None else '-'}   {'' if ok else why}")
    w = P.get('wps_by_sixth') or []
    if w and max(w[1:5]) - min(w[1:5]) < .5: bad += 1; print('LOOK  speech speed hardly changes between the parts: give the crisis or the feeling its own tempo')
    print('\n', 'all inside' if not bad else f'{bad} to look at'); return bad

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('video'); a.add_argument('out'); a.add_argument('--check', action='store_true'); a.add_argument('--events'); a.add_argument('--fx'); a.add_argument('--sheet', nargs=3, type=float); a = a.parse_args()
    v, o = os.path.abspath(a.video), os.path.abspath(a.out); os.makedirs(o, exist_ok=True)
    if a.sheet: s, e, d = a.sheet; ts = list(np.arange(s, e, d)); return sheet(v, f'{o}/dense_{s:g}-{e:g}', ts, 6, 300, 24)
    q = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', v], capture_output=True, text=True).stdout)['streams']; vs = next(s for s in q if s['codec_type'] == 'video'); au = next((s for s in q if s['codec_type'] == 'audio'), None)
    rot = any(abs(int(d.get('rotation', 0))) in (90, 270) for d in vs.get('side_data_list', [])); w_, h_ = (vs['height'], vs['width']) if rot else (vs['width'], vs['height'])
    P = dict(file=os.path.basename(v), seconds=round(dur_of(v), 1), size=f'{w_}x{h_}', fps=vs['r_frame_rate'] if vs['r_frame_rate'] == vs.get('avg_frame_rate') else f"{vs['r_frame_rate']} not constant", video_codec=vs['codec_name'])
    if not au: sys.exit('no sound track in this file')
    P['audio_codec'] = au['codec_name']; P['audio_rate'] = int(au['sample_rate'])
    if a.check:                                                                                                # whole file once: black and frozen pictures
        x = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', v, '-an', '-vf', 'scale=270:-2,blackdetect=d=0.03:pix_th=0.05,freezedetect=n=-60dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
        P['black_s'] = round(sum(map(float, re.findall(r'black_duration:([\d.]+)', x))), 2); f = re.findall(r'freeze_start: ([\d.]+)(?:.*?freeze_duration: ([\d.]+))?', x, re.S); f = [(float(s), float(d) if d else P['seconds'] - float(s)) for s, d in f]
        P['frozen_longest_s'] = round(max([d for _, d in f] or [0]), 2); P['frozen_at'] = [round(s, 1) for s, d in f if d > .5][:8]
    P['audio_minus_video_start_ms'] = round((float(au.get('start_time', 0)) - float(vs.get('start_time', 0))) * 1000, 1); P['audio_minus_video_length_s'] = round(float(au.get('duration', P['seconds'])) - float(vs.get('duration', P['seconds'])), 2)
    st = os.stat(v); key = f'{v} {st.st_size} {st.st_mtime_ns}'; kf = o + '/source.txt'
    if not os.path.exists(kf) or open(kf).read() != key:                                                       # new or re-exported file: never reuse old measurements
        [os.remove(f'{o}/{f}') for f in ('mix.wav', 'words.json', 'voice.wav', 'back.wav', 'shots.json') if os.path.exists(f'{o}/{f}')]; open(kf, 'w').write(key)
    if not os.path.exists(o + '/mix.wav'): sp.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vn', '-af', 'aresample=44100:async=1:first_pts=0', '-ac', '2', o + '/mix.wav'], check=True)
    if a.events:                                                                                               # quick: only the voice/background split is needed
        if not a.fx and not os.path.exists(o + '/back.wav'): job_split(v, o)
        return events(v, o, json.load(open(a.events)), a.fx)
    todo = [(j, f) for j, f in ((job_words, 'words.json'), (job_split, 'voice.wav'), (job_shots, 'shots.json')) if not os.path.exists(f'{o}/{f}')]
    with cf.ProcessPoolExecutor(max_workers=min(3, os.cpu_count() or 1)) as X:
        for x in [X.submit(j, v, o) for j, _ in todo]: x.result()
        W = json.load(open(o + '/words.json')); sh = json.load(open(o + '/shots.json')); h = max(1, len(sh) // 3 + 1); pic = sum(X.map(job_picture, [(v, sh[i:i + h]) for i in range(0, len(sh), h)]), [])
    ln = [e - s for s, e in sh]; D = P['seconds']; z = [p['zoom'] for p in pic if p['zoom']]; pn = [p['pan'] for p in pic if p['zoom']]
    P.update(shots=len(sh), shot_mean=round(float(np.mean(ln)), 2), shot_median=round(float(np.median(ln)), 2), shot_longest=round(max(ln), 2), cuts_first_15s=sum(0 < s < 15 for s, _ in sh), shot_mean_by_quarter=[round(float(np.mean([e - s for s, e in sh if D * j / 4 <= s < D * (j + 1) / 4] or [0])), 2) for j in range(4)],
        brightness_median=round(float(np.median([p['bright'] for p in pic])), 2), burnt_median_pct=round(100 * float(np.median([p['burnt'] for p in pic])), 1), burnt_worst_pct=round(100 * max(p['burnt'] for p in pic), 1))
    if z: P.update(share_push_in=round(float(np.mean([x > 1.06 for x in z])), 2), share_pull_out=round(float(np.mean([x < .943 for x in z])), 2), share_pan=round(float(np.mean([x > .05 for x in pn])), 2), share_still=round(float(np.mean([abs(x - 1) < .02 and y < .02 for x, y in zip(z, pn)])), 2))
    L = sound(v, o, W, sh, P); json.dump(P, open(o + '/summary.json', 'w'), indent=1); json.dump(pic, open(o + '/shots_measured.json', 'w'), indent=0)
    for k, x in P.items(): print(f'{k:<28} {x}')
    print('\n   time  w/s   Hz spread  over-bg voice  line'); [print(f"{l['t']:7.2f} {l['wps']:4.1f} {str(l['hz']):>4} {str(l['spread']):>5} {l['over']:7.1f} {l['main_voice']:6.2f}  {l['text']}") for l in L]
    sheet(v, o + '/shots', [s + (e - s) * .5 for s, e in sh], 6, 300, 24, [f'{i + 1} {s:.1f}s' for i, (s, e) in enumerate(sh)]); sheet(v, o + '/hook', list(np.arange(0, 4, .25)), 8, 240, 16)
    if a.check: sys.exit(1 if check(P) else 0)
if __name__ == '__main__': main()
