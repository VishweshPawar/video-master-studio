"""Hand-checked word times win over the aligner: episodes/<name>/words_override.json = {"L32": [[start,end], ...one per word]}"""
import sys, json, os
ep = sys.argv[1]; f = ep + '/words_override.json'
if os.path.exists(f):
    t = json.load(open(ep + '/timings.json', encoding='utf8'))
    for i, W in json.load(open(f)).items():
        for w, (a, b) in zip([w for w in t['words'] if w['line'] == i], W): w['start'], w['end'] = a, b
    json.dump(t, open(ep + '/timings.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False); print('word overrides applied')
