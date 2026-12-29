#!/usr/bin/env python3
"""No proven setting changes silently. The approved settings live in config/approved.json of the repo.
  quality_lock.py status
  quality_lock.py propose voice.pace_max=1.5 --reason "why, and what a viewer gains"
  quality_lock.py test ID                                   runs all regression tests with the proposal
  quality_lock.py approve ID --gain "what the comparison showed" [--owner "his words"]
  quality_lock.py reject ID --reason "..."      |      quality_lock.py rollback VERSION --reason "..."
A proposal needs passed tests and a real gain. Only a change that is clearly STRICTER may go in without the owner; everything else needs his words."""
import argparse, copy, datetime, glob, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.environ.get('YT_REPO') or next((p for p in (os.path.abspath(HERE + '/' + '../' * n) for n in range(3, 7)) if os.path.exists(p + '/config/approved.json')), None) or (os.getcwd() if os.path.exists('config/approved.json') else sys.exit('run this inside the repo (config/approved.json not found)'))
C = R + '/config/'; read = lambda f: json.load(open(f, encoding='utf8')); today = datetime.date.today().isoformat()
def write(f, d): os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(d, open(f + '.tmp', 'w', encoding='utf8'), indent=1, ensure_ascii=False); os.replace(f + '.tmp', f)
UP = {'voice.pace_min', 'audio.speech_over_bed_must', 'regression.ssim_min', 'review.target', 'continuity.fps', 'continuity.side_face', 'continuity.no_face'}      # higher = stricter
DOWN = ('sync.', 'continuity.', 'voice.pace_max', 'voice.tempo_max', 'audio.lufs_tol', 'audio.true_peak', 'regression.time_factor', 'render.crf')      # lower = stricter
def leaf(d, k):
    *a, b = k.split('.')
    for x in a: d = d[x]
    if b not in d: sys.exit(f'unknown setting: {k}')
    return d, b
def stricter(k, o, n):
    o, n = (x if isinstance(x, list) else [x] for x in (o, n))
    if len(o) != len(n) or not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in o + n): return False
    return all(b >= a for a, b in zip(o, n)) if k in UP else k.startswith(DOWN) and all(b <= a for a, b in zip(o, n))
def main():
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('do', choices='status propose test approve reject rollback'.split()); P.add_argument('what', nargs='*'); [P.add_argument('--' + k) for k in ('reason', 'gain', 'owner')]; A = P.parse_args(); cur = read(C + 'approved.json'); pf = lambda i: f'{C}proposals/{i}.json'
    if A.do == 'status':
        print('approved:', cur['version'], cur['approved_on']); print('older versions:', ', '.join(sorted(os.path.basename(f)[:-5] for f in glob.glob(C + 'history/*.json'))) or 'none')
        for f in sorted(glob.glob(C + 'proposals/*.json')): d = read(f); print(f"  {d['id']} {d['status']}: {d['changes']}  {d['reason']}")
        return
    if A.do == 'propose':
        if not A.what or not A.reason: sys.exit('needs section.setting=value and --reason')
        new, ch = copy.deepcopy(cur), {}
        for x in A.what: k, v = x.split('=', 1); d, b = leaf(new, k); v = json.loads(v) if v[:1] in '[{"-0123456789tf' else v; ch[k] = [d[b], v, '' if stricter(k, d[b], v) else 'NEEDS THE OWNER']; d[b] = v
        i = f"C{len(glob.glob(C + 'proposals/*.json')) + 1:02}"; write(pf(i), dict(id=i, date=today, base=cur['version'], changes=ch, reason=A.reason, status='proposed', config=new)); print(i, ch, '\nnext: quality_lock.py test', i); return
    if A.do == 'rollback':
        h = f'{C}history/{A.what[0]}.json'
        if not os.path.exists(h) or not A.reason: sys.exit('needs a version from "status" and --reason')
        old = read(h); write(f"{C}history/{cur['version']}.json", cur); a, b, c = cur['version'].split('.'); old.update(version=f'{a}.{b}.{int(c) + 1}', approved_on=today, note=f'rolled back to {A.what[0]}: {A.reason}'); write(C + 'approved.json', old); print('now', old['version'], '= settings of', A.what[0]); return
    p = read(pf(A.what[0])); i = p['id']
    if p['base'] != cur['version']: sys.exit(f"{i} was made for {p['base']}, approved is {cur['version']}: propose it again")
    if A.do == 'test':
        t = pf(i) + '.config'; write(t, p['config']); r = subprocess.run(['bash', R + '/tests/run_all.sh'], env={**os.environ, 'YT_CONFIG': t}, capture_output=True, text=True); os.remove(t); p.update(status='tests passed' if r.returncode == 0 else 'tests failed', tested_on=today, tests=[l[:170] for l in r.stdout.splitlines() if l.startswith(('PASS', 'FAIL', 'ALL')) or 'FAILED' in l]); write(pf(i), p); print(r.stdout[-3000:]); sys.exit(r.returncode)
    if A.do == 'reject': p.update(status='rejected', why=A.reason or ''); write(pf(i), p); print(i, 'rejected'); return
    if p['status'] != 'tests passed': sys.exit(f"{i} is '{p['status']}': run the tests first")
    if not A.gain: sys.exit('--gain: what got better for the viewer? No gain, no change')
    if any(x[2] for x in p['changes'].values()) and not A.owner: sys.exit('this is not clearly stricter, so it needs the owner: ' + ', '.join(k for k, x in p['changes'].items() if x[2]) + '. Ask the owner and pass his words with --owner')
    write(f"{C}history/{cur['version']}.json", cur); a, b, _ = cur['version'].split('.'); n = dict(p['config'], version=f'{a}.{int(b) + 1}.0', approved_on=today, note=f"{i}: {A.gain}"); write(C + 'approved.json', n); p.update(status='approved', gain=A.gain, owner=A.owner, version=n['version']); write(pf(i), p); print('approved:', n['version'], '| rollback:', 'quality_lock.py rollback', cur['version'], '--reason ...')
main()
