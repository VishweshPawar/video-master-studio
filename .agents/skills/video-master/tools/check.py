#!/usr/bin/env python3
"""Objective numbers for a review. Needs python + numpy + pillow; `video` and `voice` also need ffmpeg, `voice` needs librosa.
  python check.py script  script.json [timings.json]     words per second, gaps, sentence length, speaker share
  python check.py stills  DIR_or_files...                exposure and colour per picture, flags burnt / muddy / grey ones
  python check.py video   final.mp4                      format, loudness, cuts, longest shot, silence, frozen or black picture
  python check.py voice   DIR_or_wavs...                 pitch median and spread, loudness spread between lines
It measures. It does not judge story, acting or taste."""
import sys, os, json, glob, re, subprocess as sp
import numpy as np
def files(a, ext): return sorted(f for x in a for f in (sum((glob.glob(os.path.join(x, '*.' + e)) for e in ext), []) if os.path.isdir(x) else glob.glob(x)))
def script(a):
    s = json.load(open(a[0], encoding='utf8')); n = lambda t: len(re.sub(r"\.\.\.|[-–—]", ' ', t).split()); L = s['lines']; W = sum(n(l['text']) for l in L)
    print(f"{len(L)} lines, {W} words, words by speaker:", {k: sum(n(l['text']) for l in L if l['speaker'] == k) for k in dict.fromkeys(l['speaker'] for l in L)})
    if len(a) > 1:
        t = json.load(open(a[1], encoding='utf8')); g = {l['id']: l for l in t['lines']}; prev = 0; talk = sum(l['end'] - l['start'] for l in t['lines'])
        print(f"{t['dur']:.1f} s | whole video {W/t['dur']:.2f} words/s | while talking {W/talk:.2f} words/s | silence between lines {100*(1-talk/t['dur']):.0f} %")
        for l in L:
            q = g.get(l['id'])
            if q: print(f"{l['id']} {q['start']:6.2f} {n(l['text'])/max(.05,q['end']-q['start']):4.1f} w/s  gap {q['start']-prev:4.2f}  {l['speaker'][:8]:8s} {l['text']}"); prev = q['end']
def pic(im):
    a = np.asarray(im.convert('RGB').resize((108, 192)), float) / 255; mx, mn = a.max(2), a.min(2); y = a @ [.2126, .7152, .0722]
    return dict(bright=y.mean(), burnt=(mn > .9).mean() * 100, dark=(y < .06).mean() * 100, sat=((mx - mn) / np.maximum(mx, 1e-6)).mean(), contrast=np.percentile(y, 95) - np.percentile(y, 5))
def stills(a):
    from PIL import Image
    F = files(a, ['jpg', 'png']); R = [(os.path.basename(f), pic(Image.open(f))) for f in F]
    for n, m in R:
        bad = [w for w, c in (('BURNT', m['burnt'] > 4), ('TOO BRIGHT', m['bright'] > .60), ('MUDDY', m['dark'] > 55), ('GREY', m['sat'] < .22), ('FLAT', m['contrast'] < .4)) if c]
        print(f"{n:16s} bright {m['bright']:.2f} burnt {m['burnt']:4.1f}% dark {m['dark']:4.1f}% sat {m['sat']:.2f} contrast {m['contrast']:.2f} {' '.join(bad)}")
    print('median', {k: round(float(np.median([m[k] for _, m in R])), 2) for k in R[0][1]}, '| flagged:', sum(m['burnt'] > 4 or m['bright'] > .60 or m['dark'] > 55 or m['sat'] < .22 or m['contrast'] < .4 for _, m in R), 'of', len(R))
def video(a):
    f = a[0]; P = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout)
    for s in P['streams']: print(s['codec_type'], s.get('codec_name'), s.get('width', ''), s.get('height', ''), s.get('avg_frame_rate'), s.get('duration'))
    d = float(P['format']['duration'])
    e = sp.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-vf', "scale=108:192,blackdetect=d=0.1,freezedetect=n=0.001:d=0.7", '-af', 'silencedetect=n=-50dB:d=0.4,ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    print('loudness', re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1:], 'LUFS, peak', re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)[-1:], 'dBTP (want -14 +-1, peak <= -1)')
    print('silence', re.findall(r'silence_start: ([\d.]+)', e), 'black', re.findall(r'black_start:([\d.]+)', e), 'frozen', re.findall(r'freeze_start: ([\d.]+)', e))
    v = np.frombuffer(sp.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=30,scale=54:96,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout, np.uint8).reshape(-1, 96, 54, 3).astype(np.float32)
    D = np.r_[0, np.abs(v[1:] - v[:-1]).mean((1, 2, 3))]; c = [i for i in range(2, len(D)) if D[i] > 12 and D[i] > 3 * np.median(D[max(1, i - 8):i + 9]) and D[i] == D[max(0, i - 4):i + 5].max()]
    sh = np.diff([0] + [i / 30 for i in c] + [d]); print(f"{len(sh)} shots found, average {sh.mean():.2f} s, median {np.median(sh):.2f}, longest {sh.max():.2f}, cuts in first 15 s: {sum(i < 450 for i in c)} (same-place cuts can be missed)")
def voice(a):
    import librosa; med = []; lo = []
    for f in files(a, ['wav', 'mp3', 'flac']):
        y, sr = librosa.load(f, sr=16000); p, v, _ = librosa.pyin(y, fmin=65, fmax=700, sr=sr, frame_length=1024, hop_length=256); e = librosa.feature.rms(y=y, frame_length=1024, hop_length=256)[0][:len(p)]; p = p[v & ~np.isnan(p) & (e > e.max() * .02)]
        if len(p) < 5: print(os.path.basename(f), 'no clear pitch'); continue
        st = 12 * np.log2(p / 55); db = 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9); med.append(np.median(p)); lo.append(db); print(f"{os.path.basename(f):22s} {len(y)/sr:5.2f} s  median {np.median(p):4.0f} Hz  spread {st.std():4.1f} semitones  loudness {db:5.1f} dB")
    if med: print(f"between lines: pitch {min(med):.0f}-{max(med):.0f} Hz, loudness range {max(lo)-min(lo):.1f} dB")
if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('script', 'stills', 'video', 'voice'): sys.exit(__doc__)
    globals()[sys.argv[1]](sys.argv[2:])
