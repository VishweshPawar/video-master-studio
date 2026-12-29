#!/usr/bin/env python3
"""Check a story.json before any voice or picture is made. Needs only Python.
  python3 story_check.py story.json [db/productions.json]
FAIL = must be fixed, LOOK = decide and write down why. It finds missing parts and dull stretches. It cannot tell if a story is good."""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from to_studio import gap                                  # the same silences the voice engine will get
HERE = os.path.dirname(os.path.abspath(__file__)); BAND = dict(wps=[2.95, 3.5], sentence_words=[4, 9])      # whole video, pauses included
CF = HERE + '/../../../../config/approved.json'
if os.path.exists(CF): v = json.load(open(CF, encoding='utf8'))['voice']; BAND['wps'] = [round(v['normal_wps'] * v[k], 2) for k in ('pace_min', 'pace_max')]      # one source: the approved settings (the same as pace.py)
FILLER = ['suddenly', 'little did', 'you won\'t believe', 'but wait', 'as you can see', 'and that\'s when', 'in that moment', 'i realized that', 'the moral', 'lesson']
def names():
    """the fixed names for the variety check, read from the guides: a new way to say the same thing does not count as something new"""
    st, wo = [open(f'{HERE}/../references/{f}.md', encoding='utf8').read() for f in ('story', 'worlds-cast')]; part = lambda a, b: st[st.index(a):st.index(b)]; first = lambda t, c: [r.split('|')[c].strip().lower() for r in t.splitlines() if r.startswith('|') and not re.match(r'\|[-| ]+$', r)][1:]
    line = lambda t, k: [x.strip(' .').lower() for x in re.search(r'\*\*`' + k + r'`:\*\*(.+)', t)[1].split('·')]
    return dict(hook_type=first(part('## 3. Hooks', '**Choose.**'), 2) + ['rule of the town'], shape=first(part('## 4. Structure', '**Beats**'), 1), twist_type=first(part('## 6. Twists', '**Payoffs'), 1), ending_type=line(st, 'ending_type'), tone=line(st, 'tone'), world_type=line(wo, 'world_type'), hero_type=line(wo, 'hero_type'))
n = lambda t: len(re.findall(r"[A-Za-z0-9'’-]+", t)); R = []
sent = lambda t: [x for x in re.split(r'[.!?…]+', re.sub(r'\b(Mrs|Mr|Ms|Dr|St|No)\.', r'\1', t)) if n(x)]                      # "Mrs. Crumb" is not the end of a sentence
def row(k, name, msg): R.append((k, name, msg))
def ok(c, name, good, bad, hard=True): row('PASS' if c else 'FAIL' if hard else 'LOOK', name, good if c else bad)
def main():
    s = json.load(open(sys.argv[1], encoding='utf8')); led = json.load(open(sys.argv[2], encoding='utf8')) if len(sys.argv) > 2 else []; L = s['lines']; T = []; t = 0
    for i, l in enumerate(L):                         # estimated clock: speech + gaps + chosen pause + wordless action
        l['w'] = n(l['text']); t += l.get('pause', 0); l['t'] = t; t += l['w'] / l.get('wps', 3.6) + l.get('action_s', 0) + gap(l, L[i + 1] if i + 1 < len(L) else None, i); l['e'] = t
    dur = t; pos = {l['id']: l['t'] for l in L}; W = sum(l['w'] for l in L); act = sum(l.get('action_s', 0) for l in L)
    print(f"{s.get('title')}: {len(L)} lines, {W} words, about {dur:.0f} s, {W / dur:.2f} words/s over the whole video ({act:.1f} s wordless action)")
    # --- bones
    h = s.get('hero', {}); [ok(bool(h.get(k)), f'hero.{k}', h.get(k, ''), 'missing' if k != 'flaw' else 'no flaw: fine for "the trick" or a hero who is right from the start, otherwise write one', k != 'flaw') for k in ('name', 'want', 'flaw', 'fear', 'can_lose')]
    ok(bool(s.get('rule')), 'rule', s.get('rule', ''), 'missing: write the strange fact of this world, even if nobody forbids anything', False); ok(n(s.get('rule', '')) <= 16, 'rule is short', f"{n(s.get('rule', ''))} words", 'over 16 words: a child must repeat it after one hearing')
    ok(bool(s.get('twist')) and bool(s.get('new_meaning')), 'twist changes the meaning', s.get('new_meaning', ''), 'write what the viewer believed before, and what is true after ("twist", "new_meaning")')
    ok(bool(s.get('why_only_here')), 'world matters', s.get('why_only_here', ''), 'write why this story cannot happen in another place ("why_only_here")')
    tg = s.get('target_s'); ok(bool(tg) and abs(dur - tg) <= .1 * tg, 'length', f'{dur:.0f} s, planned {tg}', f'{dur:.0f} s, planned {tg}: cut, or say why it may be longer' if tg else 'write the planned length into "target_s"', False)
    # --- everything that is named must exist
    ca = set(s.get('cast') or {}); un = sorted({l['speaker'] for l in L} - ca); ok(not un, 'speakers are in the cast', ', '.join(sorted(ca)), 'no cast entry for ' + ', '.join(un))
    ids = [l['id'] for l in L]; bad = [str(x) for q in s.get('questions', []) for x in (q.get('opens'), q.get('closes')) if x not in ids] + [str(x) for p in s.get('plants', []) for x in (p.get('line'), p.get('payoff')) if x not in ids]; ok(not bad and len(set(ids)) == len(ids), 'line numbers exist', 'yes', 'unknown or double: ' + ', '.join(bad or [i for i in ids if ids.count(i) > 1]))
    nw = [str(l['new']).lower().strip() for l in L if l.get('new')]; du = sorted({x for x in nw if nw.count(x) > 1 or n(x) < 2}); ok(not du, '"new" is really new', f'{len(nw)} different things', 'repeated or empty words: ' + ', '.join(du), False)
    # --- hook
    f = L[0]; ok(f['w'] <= 14, 'first line', f['text'], f"{f['w']} words: cut to 14 or fewer"); ok(bool(f.get('see')), 'first picture', f.get('see', ''), 'no "see" on the first line'); op = [l for l in L if l['t'] < 6]
    ok(sum(bool(l.get('new')) for l in op) >= 3, 'three new things in 6 s', ', '.join(l['new'] for l in op if l.get('new')), f"only {sum(bool(l.get('new')) for l in op)} in the first 6 s")
    ok(not re.match(r"\s*(hi|hey|welcome|my name is|today|once upon)", f['text'].lower()), 'no introduction', 'starts inside the story', 'never open with a greeting or a name')
    # --- beats
    b = {}; [b.setdefault(l.get('beat'), l['t'] / dur) for l in L]
    for k, lo, hi in (('hook', 0, .02), ('hero', 0, .30), ('want', .02, .35), ('complication', .15, .60), ('reversal', .35, .80), ('crisis', .50, .90), ('choice', .55, .95), ('payoff', .60, .98), ('button', .85, 1)):
        if k not in b: row('FAIL' if k in ('hook', 'payoff') else 'LOOK', f'beat {k}', 'missing: right if this story works without it, then say why')
        else: ok(lo <= b[k] <= hi, f'beat {k}', f'at {100 * b[k]:.0f} %', f'at {100 * b[k]:.0f} %, usually {100 * lo:.0f}-{100 * hi:.0f} %', False)
    c = sum(l.get('beat') == 'complication' for l in L); ok(c >= 2, 'complications', f'{c}', f'{c}: does the first solution fail, or cost something?', False)
    # --- open questions: never a second without one
    Q = s.get('questions', []); ok(len(Q) >= 3, 'open questions', f'{len(Q)}', f'{len(Q)}: list at least 3 with "opens" and "closes"')
    if Q:
        hole = [l for l in L if l['t'] < dur * .92 and not any(pos.get(q['opens'], 1e9) <= l['t'] < pos.get(q['closes'], dur) for q in Q)]; ok(not hole, 'a question is always open', 'yes', 'nothing pulls the viewer on at ' + ', '.join(f"{l['id']} ({l['t']:.0f} s)" for l in hole[:6]))
        fq = min(Q, key=lambda q: pos.get(q['opens'], 1e9)); ok(pos.get(fq['closes'], 0) >= dur * .7, 'first question', f"\"{fq['q']}\" is answered by the ending", f"\"{fq['q']}\" is answered at {100 * pos.get(fq['closes'], 0) / dur:.0f} %: then it is the wrong hook (law 2)")
        big = max(Q, key=lambda q: pos.get(q['closes'], 0) - pos.get(q['opens'], 0)); ok(pos.get(big['closes'], 0) >= dur * .7, 'main question', f"\"{big['q']}\" stays open until {pos.get(big['closes'], 0):.0f} s", 'answered too early: hold it past 70 %')
    P = s.get('plants', []); good = [p for p in P if p.get('line') in pos and p.get('payoff') in pos and pos[p['payoff']] - pos[p['line']] >= dur * .2]; ok(len(good) >= 2, 'plants that pay off', ', '.join(p['what'] for p in good), f'{len(good)} with at least 20 % of the video between plant and payoff: need 2')
    # --- something new all the time
    N = [l['t'] for l in L if l.get('new')] + [dur]; g = max(((y - x, x) for x, y in zip([0] + N, N)), default=(0, 0)); ok(g[0] <= 5, 'something new', f'longest stretch without it {g[0]:.1f} s', f'{g[0]:.1f} s without anything new after {g[1]:.0f} s', False)
    # --- words and tempo
    lo, hi = BAND['wps'][:2]; ok(lo <= W / dur <= hi, 'words per second', f'{W / dur:.2f}', f'{W / dur:.2f}, want {lo}-{hi}: under it add story, over it cut words'); sen = [n(x) for l in L for x in sent(l['text'])]; av = sum(sen) / len(sen); ok(BAND['sentence_words'][0] <= av <= BAND['sentence_words'][1], 'sentence length', f'{av:.1f} words', f"{av:.1f} words, want {BAND['sentence_words'][0]}-{BAND['sentence_words'][1]}"); lg = [l['id'] for l in L if any(n(x) > 18 for x in sent(l['text']))]; ok(not lg, 'no long sentences', 'none over 18 words', ', '.join(lg), False)
    x = [sum(l['w'] for l in L if dur * j / 6 <= l['t'] < dur * (j + 1) / 6) / (dur / 6) for j in range(6)]; ok(max(x) - min(x) >= .7, 'tempo changes', ' '.join(f'{y:.1f}' for y in x), 'same speed everywhere: ' + ' '.join(f'{y:.1f}' for y in x), False)
    d = sum(l['w'] for l in L if l['speaker'] != 'narrator') / W; sp = {l['speaker'] for l in L} - {'narrator'}; ok(len(sp) >= 2 and d >= .08, 'characters speak', f"{len(sp)} besides the narrator, {100 * d:.0f} % of the words", f'{len(sp)} speakers, {100 * d:.0f} % of the words: give people their own lines', False)
    em = {l.get('emotion') for l in L}; ok(len(em) >= 5, 'different feelings', ', '.join(sorted(map(str, em))), f'only {len(em)}', False); ok(all(l.get('emotion') and l.get('see') for l in L), 'every line has feeling and picture', 'yes', 'missing on ' + ', '.join(l['id'] for l in L if not (l.get('emotion') and l.get('see'))))
    tx = ' '.join(l['text'] for l in L).lower(); q = [w for w in FILLER if w in tx]; ok(not q, 'no filler phrases', 'none', ', '.join(q), False); a = len(re.findall(r'\b(and )?then\b', tx)); bs = len(re.findall(r'\b(but|so|except|instead|until|unless)\b', tx)); ok(bs >= a, 'but / so, not and then', f'{bs} against {a}', f'{bs} but/so against {a} then: connect by cause', False)
    # --- variety against what we already made
    V = names()
    for k, back in (('world_type', 3), ('hook_type', 3), ('shape', 1), ('twist_type', 3), ('ending_type', 3), ('tone', 1), ('hero_type', 1)):
        v = str(s.get(k, '')).lower()
        if v not in V[k]: row('LOOK', f'variety {k}', f'"{v}" is not one of the fixed names: ' + ', '.join(V[k])); continue
        old = [e.get('title') for e in led[-back:] if str(e.get(k, '')).lower() == v]; ok(not old, f'variety {k}', v, f'"{v}" was used in {", ".join(map(str, old))}', False)
    for k, name, m in R: print(f'{k:5} {name:<36} {m}')
    fl, lo = sum(r[0] == 'FAIL' for r in R), sum(r[0] == 'LOOK' for r in R); print(f'\n{fl} FAIL, {lo} LOOK, {len(R) - fl - lo} PASS'); sys.exit(1 if fl else 0)
if __name__ == '__main__': main()
