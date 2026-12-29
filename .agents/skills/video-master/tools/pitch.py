#!/usr/bin/env python3
"""Does the anti-average pitch step help? Counts his picks.
  pitch.py                              show the count
  pitch.py pick NAME skill|normal|both  what he picked for this video
  pitch.py result NAME "numbers"        how that video did after upload
  add --test to pick for a pitch test that makes no video"""
import datetime, json, pathlib, sys
F = pathlib.Path(__file__).resolve().parent.parent / 'db' / 'pitch_test.json'
rows = json.loads(F.read_text(encoding='utf8')) if F.exists() else []
a = [x for x in sys.argv[1:] if x != '--test']
if a[:1] == ['pick'] and len(a) == 3 and a[2] in ('skill', 'normal', 'both'):
    rows.append({'date': datetime.date.today().isoformat(), 'name': a[1], 'picked': a[2], 'video': '--test' not in sys.argv, 'result': ''})
elif a[:1] == ['result'] and len(a) == 3 and any(r['name'] == a[1] for r in rows):
    [r for r in rows if r['name'] == a[1]][-1]['result'] = a[2]
elif a:
    sys.exit(__doc__)
if a:
    F.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n', encoding='utf8')
n = lambda k, v: sum(r['picked'] == k and r['video'] == v for r in rows)
print(f'pitch step used {len(rows)} times')
for v, label in ((True, 'videos'), (False, 'tests without a video')):
    print(f'{label}: skill pitch {n("skill", v)}, normal pitch {n("normal", v)}, both {n("both", v)}')
for r in rows:
    if r['video']:
        print(f"  {r['date']} {r['name']}: {r['picked']}  {r['result'] or '(no numbers yet)'}")
