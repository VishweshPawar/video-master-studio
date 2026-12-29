#!/usr/bin/env python3
"""Measure a script written in the standard form (workflows/scripting.md, section 4).
  python3 script_check.py script.md     or     python3 script_check.py --selftest
Optional helper, Python 3.8+ only. It counts. It cannot tell whether a story is good."""
import re, sys

HEAD = re.compile(r'^(TITLE|CONTAINER|GENRE|TARGET|PACE):\s*(.*)$')
SPEAKER = re.compile(r"^([A-Z][A-Z0-9 .'-]{0,28}):\s*(.*)$")
TAG = re.compile(r'\[([A-Z]+)(?::\s*([^\]]*))?\]')
STOCK = """have you ever wondered|imagine this|picture this|in a world where|in this video|in today's video|welcome back|before we start|without further ado
but here's the twist|but here's the thing|here's the thing|little did|what happened next|changed everything|never be the same|that's when it hit|let that sink in
buckle up|stay with me|you won't believe|smash that|delve|testament to|tapestry|pivotal|underscore|navigate the|embark|unravel|serves as|moreover
experts say|many believe|studies show|in the end,|maybe that's the lesson|heart-wrenching|countless"""
STOCK = STOCK.replace('\n', '|').split('|')             # symptoms to look at, not forbidden words (workflows/humanizing.md section 3)
words = lambda t: len(re.findall(r"[^\W_]+(?:['’.,-][^\W_]+)*", t))
sentences = lambda t: [x for x in re.split(r'(?<=[.!?…])["”’)]*\s+', re.sub(r'\b(Mr|Mrs|Ms|Dr|St)\.|(?:…|\.\.\.)(?=\s+[a-z])', r'\1', t)) if words(x)]     # "Red… you're out" is one sentence


def parse(text):
    """-> header, parts [{name, items}]; an item is (kind, value): ('say', text) or (TAG, value)"""
    text = text[max(0, text.find('\nTITLE:')):]  # notes above the script are not spoken
    head, parts = {}, []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(('```', '---')):
            continue
        if HEAD.match(line) and not parts:
            k, v = HEAD.match(line).groups(); head[k] = v.strip(); continue
        if line.startswith('#'):
            parts.append(dict(name=line.lstrip('# '), items=[])); continue
        if not parts:
            parts.append(dict(name='(start)', items=[]))
        items, pos = parts[-1]['items'], 0
        line = line if line.startswith('[') else SPEAKER.sub(r'\2', line)
        for m in list(TAG.finditer(line)) + [None]:             # spoken words and [tags] in the order they come
            said = SPEAKER.sub(r'\2', line[pos:m.start() if m else None].strip())
            if said: items.append(('say', said))
            if m: items.append((m[1], m[2] or '')); pos = m.end()
    return head, parts


num = lambda v: float((re.search(r'[\d.]+', v) or ['0'])[0].strip('.') or 0)


def report(text):
    head, parts = parse(text); out = []
    short = head.get('CONTAINER', '').lower().startswith('short')
    pace = num(head.get('PACE', '')) or (3.1 if short else 2.5)
    said = [v for p in parts for k, v in p['items'] if k == 'say']; W = sum(map(words, said))
    if not W: return ['No spoken words found. Is the script in the standard form?'], 0, 0
    if 'TITLE' not in head: out.append('LOOK not in the standard form: titles and picture notes may be counted as speech. Count the spoken words alone')
    t = 0; gap = (0, 0); last_see = 0; rows = []; quiet = 0; loose = []; paces = [pace]
    for p in parts:
        start = t; w = still = 0; proof = any(k in ('SOURCE', 'VERIFY') for k, _ in p['items'])
        for k, v in p['items']:
            if k == 'say':
                t += words(v) / pace; w += words(v)
                if not proof and re.search(r'\d|\b(per ?cent|million|billion|study|studies|scientists|researchers)\b', v): loose.append((p['name'], v))
            elif k == 'PACE' and num(v): pace = num(v); paces.append(pace)
            elif k in ('PAUSE', 'PLAY'):
                t += num(v); quiet += num(v); still += num(v)
                if k == 'PLAY': gap = max(gap, (t - num(v) - last_see, last_see)); last_see = t
            elif k == 'SEE':
                gap = max(gap, (t - last_see, last_see)); last_see = t
        rows.append((p['name'], start, t, w, still))
    gap = max(gap, (t - last_see, last_see))
    target = num(head.get('TARGET', ''))
    out.append(f"{head.get('TITLE', 'untitled')}: {W} words, about {t:.0f} s = {t - quiet:.0f} s of speech + {quiet:.0f} s of planned silence and wordless action")
    out.append(f"     spoken pace {W / (t - quiet):.1f} words a second ({min(paces)}-{max(paces)} as marked), overall pace {W / t:.1f}")
    if target: out.append(f"{'OK  ' if abs(t - target) <= .1 * target else 'LOOK'} length: target {target:.0f} s, {100 * (t - target) / target:+.0f} %")
    if target and head.get('GENRE') == 'fiction' and .95 * target < t <= 1.1 * target: out.append('LOOK no room: speech and marked silences already fill the target, pictures without a marked time come on top')
    for name, a, b, w, still in rows: out.append(f"     {a:5.0f}-{b:<5.0f}s {100 * a / t:3.0f}-{100 * b / t:<3.0f}%  {w:4} words  {name}" + (f'  ({w / (b - a - still):.1f} spoken)' if w and len(set(paces)) > 1 else ''))
    S = [x for v in said for x in sentences(v)]; n = [words(x) for x in S]; limit = 18 if short else 26; first = num(head.get('PACE', '')) or paces[0]
    out.append(f"{'OK  ' if not short or n[0] <= 14 else 'LOOK'} first sentence: {n[0]} words, done at {n[0] / first:.1f} s: {S[0]}")
    avg = sum(n) / len(n)
    out.append(f"{'LOOK' if avg < 5 else 'OK  '} average sentence {avg:.1f} words" + (': very short throughout, may sound chopped (studied story hits: 6-11)' if avg < 5 else ''))
    out += [f"LOOK long sentence ({c} words): {x}" for x, c in zip(S, n) if c > limit]
    low = ' '.join(said).lower().replace('’', "'")
    out += [f'LOOK stock phrase, does it do work here? "{f}"' for f in STOCK if f in low]
    run = top = same = most = 1; start = lambda x: re.findall(r"[\w'’]+", x.lower())[0]
    for x, y in zip(S, S[1:]):
        run = run + 1 if abs(words(x) - words(y)) <= 2 else 1; same = same + 1 if start(x) == start(y) else 1; top, most = max(top, run), max(most, same)
    ask = sum(x.rstrip('"”’)').endswith('?') for x in S); flip = len(re.findall(r"\b(?:not|n't) (?:just |only |about )?[^.!?]{2,50}?[,.;:–—-] ?(?:it's|it is|it was|they're|but)\b", low))
    out.append(f"{'OK  ' if top < 7 else 'LOOK'} rhythm: {top} sentences of about the same length in a row, lengths {min(n)}-{max(n)}")
    out.append(f"{'OK  ' if most < 4 else 'LOOK'} openings: {most} sentences in a row start with the same word")
    if ask > max(3, .15 * len(S)): out.append(f'LOOK {ask} questions in {len(S)} sentences')
    if flip > 1: out.append(f'LOOK {flip} x "not X, it\'s / but Y"')
    a, b = len(re.findall(r'\band then\b', low)), len(re.findall(r'\b(but|so|because|until|except|instead)\b', low))
    out.append(f"{'OK  ' if b >= a else 'LOOK'} cause: {b} x but/so/because, {a} x and then")
    lim = 8 if short else 30
    out.append(f"{'OK  ' if gap[0] <= lim else 'LOOK'} longest stretch without a picture note: {gap[0]:.0f} s, from second {gap[1]:.0f} (a note is not yet a change)")
    if head.get('GENRE', '').lower() not in ('fiction', ''):
        out += [f'LOOK number or study without [SOURCE] or [VERIFY] in part "{p}": {v}' for p, v in loose]
    return out, W, t


def selftest():
    s = """TITLE: T\nCONTAINER: short\nGENRE: education\nTARGET: 10\nPACE: 2\n\n## Hook\nNARRATOR: One two three four.\n[SEE: a lamp]\nKID: Five six! [PAUSE: 1.5]\n## End\nIt costs 1,000 coins, Dr. Who. [PLAY: 3 s]\n"""
    out, w, t = report(s); txt = '\n'.join(out)
    assert w == 12 and abs(t - 10.5) < .01, (w, t)
    slow = report(s.replace('## End', '## End\n[PACE: 1]'))
    assert abs(slow[2] - 13.5) < .01 and '1.0-2.0 as marked' in slow[0][1], slow
    assert 'first sentence: 4 words' in txt and 'without [SOURCE]' in txt and 'OK   length' in txt, txt
    flat = '\n'.join(report('CONTAINER: long\n## A\n' + "It's not luck, it's skill. " * 8 + 'Let that sink in.')[0])
    assert all(x in flat for x in ('LOOK rhythm: 9', 'LOOK openings: 8', 'LOOK 8 x', 'let that sink in')), flat
    assert 'without [SOURCE]' not in '\n'.join(report(s + '[SOURCE: x]\n')[0])
    assert parse('Notes, many words.\n\n' + s) == parse(s)
    assert 'not in the standard form' in '\n'.join(report('**Title:** x\nVoice: One two.')[0]) and 'standard form' not in txt
    assert len(sentences('Red… you are out. And then... I ran.')) == 3
    full = s.replace('education', 'fiction').replace('TARGET: 10', 'TARGET: 10.5')
    assert 'no room' in '\n'.join(report(full)[0]) and 'no room' not in txt
    print('selftest ok')


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    if sys.argv[1] == '--selftest': selftest()
    else: print('\n'.join(report(open(sys.argv[1], encoding='utf-8').read())[0]))
