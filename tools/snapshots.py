#!/usr/bin/env python3
"""Reference pictures of a video for Git (never the video itself): 8 shots on one sheet.
  python3 tools/snapshots.py NAME [...]   -> docs/snapshots/NAME.jpg"""
import json, pathlib, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
if not sys.argv[1:]: sys.exit(__doc__)
for name in sys.argv[1:]:
    ep = R / 'studio' / 'episodes' / name
    ids = [s['id'] for s in json.loads((ep / 'shots.json').read_text())['shots']]
    pick = [ids[round(i * (len(ids) - 1) / 7)] for i in range(8)]
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['node', 'render.mjs', '--ep', str(ep), '--shot', ','.join(pick), '--n', '1', '--scale', '0.25', '--out', d], cwd=R / 'studio' / 'engine', check=True)
        files = sorted(pathlib.Path(d).glob('*.[pj][pn]g'))
        assert len(files) == 8, f'{name}: {len(files)} pictures, expected 8'
        for i, f in enumerate(files): f.rename(f.with_name(f'{i}{f.suffix}'))
        out = R / 'docs' / 'snapshots' / f'{name}.jpg'; out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f'{d}/%d{files[0].suffix}', '-vf', 'tile=4x2:padding=6', '-frames:v', '1', '-q:v', '4', str(out)], check=True)
    print('saved', out.relative_to(R))
