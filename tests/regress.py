"""Did the picture, sound or speed change against the approved baseline?
  python tests/regress.py [--run EPISODE_DIR --ms N]      compare (exit 1 on a regression)
  python tests/regress.py --accept "what got better" --owner "his words"      the last complete comparison becomes the new baseline. Look at tests/out/compare.jpg first; --owner is needed as soon as something changed
Pictures: 0.4 scale stills of the benchmark, "shorter" and "nine". A wanted improvement does not have to look identical: look at compare.jpg, then --accept it."""
import argparse, datetime, glob, hashlib, json, os, shutil, subprocess, sys
os.environ.setdefault('STUDIO_FAST', '0')      # the approved pictures were drawn in normal mode
import numpy as np; from PIL import Image; from scipy.ndimage import uniform_filter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = R + '/tests/baseline'; O = R + '/tests/out/stills'; C = json.load(open(os.environ.get('YT_CONFIG') or R + '/config/approved.json')); S = C['regression']
P = argparse.ArgumentParser(); [P.add_argument('--' + k) for k in ('run', 'ms', 'accept', 'owner')]; A = P.parse_args()
SHOTS = {'bench': '0.5,1.4,2.6,4.2,6.7,7.4,8.8,10.4,11.9,12.5,13.2,14.2', 'shorter': '0.9,11.6,26.3,44.0,60.5', 'nine': '2.2,24.4,50.5,73.5,98.0'}
ST = R + '/tests/out/regress_state.json'
def state(): return {os.path.relpath(f, R): hashlib.sha256(open(f, 'rb').read()).hexdigest() for f in sorted(glob.glob(O + '/*/*.jpg')) + glob.glob(R + '/tests/out/metrics.json')}
if A.accept:
    D = json.load(open(ST)) if os.path.exists(ST) else sys.exit('nothing to accept: run tests/run_all.sh first')
    if os.environ.get('YT_CONFIG') or D['settings'] != C['version'] or D['trial']: sys.exit('not accepted: the comparison was not made with the approved settings. Run tests/run_all.sh again')
    if D['sha'] != state() or len(D['sha']) != sum(len(t.split(',')) for t in SHOTS.values()) + 1: sys.exit('not accepted: files in tests/out are not those of the last complete comparison. Run tests/run_all.sh again')
    print('changed against the old baseline:', ', '.join(D['changed']) or 'nothing')
    if D['changed'] and not A.owner: sys.exit('not accepted: show him tests/out/compare.jpg (above = old, below = new) and pass his words with --owner')
    os.makedirs(B + '/history', exist_ok=True); day = datetime.date.today().isoformat(); json.dump(dict(date=day, config=C['version'], why=A.accept, owner=A.owner, changed=D['changed']), open(f"{B}/history/{day}_{len(os.listdir(B + '/history'))}.json", 'w'), indent=1)
    for f in glob.glob(O + '/*/*.jpg'): g = f.replace(O, B); os.makedirs(os.path.dirname(g), exist_ok=True); shutil.copy(f, g)
    m = R + '/tests/out/metrics.json'; os.path.exists(m) and shutil.copy(m, B + '/metrics.json'); sys.exit(print('new baseline:', A.accept))
for f in [ST, *glob.glob(O + '/*/*.jpg')]: os.path.exists(f) and os.remove(f)      # only what this run really made can be accepted
ps = [subprocess.Popen(['node', R + '/studio/engine/render.mjs', '--ep', f'{R}/studio/episodes/{e}', '--scale', '0.4', '--stills', t, '--out', f'{O}/{e}'], stdout=subprocess.DEVNULL) for e, t in SHOTS.items()]; assert not any([p.wait() for p in ps]), 'rendering failed'
def ssim(a, b):
    f = lambda x: uniform_filter(x, 7); a, b = a / 255., b / 255.; ma, mb = f(a), f(b); va, vb, c = f(a * a) - ma ** 2, f(b * b) - mb ** 2, f(a * b) - ma * mb; return float((((2 * ma * mb + 1e-4) * (2 * c + 9e-4)) / ((ma ** 2 + mb ** 2 + 1e-4) * (va + vb + 9e-4))).mean())
bad = 0; pairs = []; changed = []
for e in SHOTS:
    v = []
    for f in sorted(glob.glob(f'{B}/{e}/*.jpg')):
        g = f.replace(B, O); q = ssim(*[np.asarray(Image.open(x).convert('L'), float) for x in (f, g)]) if os.path.exists(g) else 0; v.append(q); pairs.append((q, f, g)); q < S['ssim_min'] and changed.append(os.path.basename(f))
    good = bool(v) and min(v) >= S['ssim_min']; bad += not good; print('PASS' if good else 'FAIL', f'picture {e}: {len(v)} stills, likeness min {min(v or [0]):.4f} mean {np.mean(v or [0]):.4f}   [>= {S["ssim_min"]}]')
low = [p for p in sorted(pairs) if os.path.exists(p[2])][:6]
if low:
    im = [Image.open(x).resize((216, 384)) for q, f, g in low for x in (f, g)]; W = Image.new('RGB', (216 * len(low), 768)); [W.paste(x, (216 * (i // 2), 384 * (i % 2))) for i, x in enumerate(im)]; W.save(R + '/tests/out/compare.jpg')      # upper row = baseline, lower row = now
if A.run:
    T = json.load(open(A.run + '/timings.json')); Q = json.load(open(A.run + '/cues.json')); m = dict(dur=T['dur'], words=len(T['words']), events=len(Q['events']), starts=[round(l['start'], 2) for l in T['lines']], ms_per_frame=float(A.ms or 0)); json.dump(m, open(R + '/tests/out/metrics.json', 'w')); b = B + '/metrics.json'
    if os.path.exists(b):
        b = json.load(open(b)); good = abs(m['dur'] - b['dur']) < .25 and m['words'] == b['words'] and m['events'] == b['events'] and max(abs(x - y) for x, y in zip(m['starts'], b['starts'])) < .25; bad += not good; good or changed.append('voice and sound'); print('PASS' if good else 'FAIL', f"voice and sound: {m['dur']:.2f} s, {m['words']} words, {m['events']} effects   [{b['dur']:.2f} s, {b['words']}, {b['events']}]")
        slow = m['ms_per_frame'] / max(1, b['ms_per_frame']); print('PASS' if slow < S['time_factor'] else 'P3  ', f"speed: {m['ms_per_frame']:.0f} ms per frame   [baseline {b['ms_per_frame']:.0f}; other computers differ, so this never fails]")
A.run and json.dump(dict(settings=C['version'], trial=bool(os.environ.get('YT_CONFIG')), changed=changed, sha=state()), open(ST, 'w'), indent=1)
sys.exit(1 if bad else 0)
