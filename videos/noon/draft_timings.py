"""python3 videos/noon/draft_timings.py -> studio/episodes/noon/timings.draft.json: guessed word times, only until the real recording is there."""
import json, os, re
R = os.path.dirname(os.path.abspath(__file__)); E = R + '/../../studio/episodes/noon'
S = {l['id']: l for l in json.load(open(R + '/story.json'))['lines']}; t = 0; LN, WD = [], []
for l in json.load(open(E + '/script.json'))['lines']:
    t += l['pause_before']; ws = l['text'].split(); d = len(ws) / S[l['id']]['wps']; c = [1.6 + len(re.sub(r'\W', '', w)) + (2.5 if re.search(r'[.!?]"?$', w) else 1.2 if w[-1] == ',' else 0) for w in ws]; a = t
    for w, k in zip(ws, c): e = t + d * k / sum(c); WD.append(dict(w=w, start=round(t + .02, 3), end=round(e - .03, 3), line=l['id'])); t = e
    LN.append(dict(id=l['id'], speaker=l['speaker'], text=l['text'], start=round(a, 3), end=round(t, 3))); t += l['pause_after']
json.dump(dict(dur=round(t + 1.2, 3), lines=LN, words=WD), open(E + '/timings.draft.json', 'w')); print(round(t + 1.2, 1), 's')
