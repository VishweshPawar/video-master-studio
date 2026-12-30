#!/usr/bin/env python3
"""Are all important files here and unchanged?   config/assets.json = what, why, licence, where from, how to restore, checksums
  python3 tools/assets.py            check (exit 1: missing, changed or unregistered file)
  python3 tools/assets.py --accept "why"      write new checksums after a wanted change (the old file stays in git history)"""
import glob, hashlib, json, os, re, sys, datetime
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = R + '/config/assets.json'; D = json.load(open(F, encoding='utf8')); os.chdir(R)
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); files = lambda a: sorted({f for g in a['files'] for f in glob.glob(g, recursive=True) if os.path.isfile(f)}); bad = []
if '--accept' in sys.argv:
    why = sys.argv[sys.argv.index('--accept') + 1]; n = 0
    for a in D['assets']:
        new = {f: sha(f) for f in files(a)}
        if new != a.get('sha256'): n += 1; a['sha256'] = new; a.setdefault('history', []).append(f"{datetime.date.today()}: {why}")
    json.dump(D, open(F, 'w', encoding='utf8'), indent=1, ensure_ascii=False); sys.exit(print(n, 'entries updated'))
for a in D['assets']:
    k = a.get('sha256', {}); here = files(a)
    bad += [f"MISSING  {f}   ({a['name']}; restore: {a['restore']})" for f in k if not os.path.exists(f)] + [f"CHANGED  {f}   ({a['name']}; restore: {a['restore']})" for f in here if f in k and sha(f) != k[f]] + [f"NEW      {f}   (not registered: add it with licence, then --accept)" for f in here if f not in k]
known = {f for a in D['assets'] for f in a.get('sha256', {})} | {f for a in D['assets'] for f in files(a)}; SKIP = re.compile(r'^docs/snapshots/|(^|/)(venv|node_modules|models|out|dist|stills\w*|sheets|\w+_run)/|^research/|^report/|^studio/episodes/[^/]+/(voice|mix)|/takes_\w+/L\d+_x\d+\.')
bad += [f"UNKNOWN  {f}   (which voice, plan, licence? add a group to config/assets.json, then --accept)" for x in 'mp3 wav flac ogg m4a ttf otf woff2 png jpg jpeg glb'.split() for f in glob.glob(f'**/*.{x}', recursive=True) if f not in known and not SKIP.search(f)]
print('\n'.join(bad) or f"assets: {sum(len(a.get('sha256', {})) for a in D['assets'])} files in {len(D['assets'])} groups, all present and unchanged"); w = [a['name'] for a in D['assets'] if a.get('warning')]; w and print('rights to clear before a paid upload:', '; '.join(w)); sys.exit(1 if bad else 0)
