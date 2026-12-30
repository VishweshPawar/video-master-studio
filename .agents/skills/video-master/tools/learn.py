#!/usr/bin/env python3
"""The memory of the system: short rows in db/*.json (video-master = every video, roblox-short-studio = this format).
  learn.py start                         what to know before a job: open mistakes, active decisions, running experiments
  learn.py find WORD                     search all rows
  learn.py add TABLE key=value ...       new row; scope=roblox puts it into the other skill. Tables: mistakes experiments research decisions reviews productions
  learn.py set ID key=value ...          change a row (status=fixed needs evidence=...)
  learn.py recur ID "what happened"      the mistake came back: counts up and asks for a check
  learn.py check                         are all rows complete and consistent? (part of the tests)
A row is added when it can change what we do next time. A reviewer's taste or one viewer's comment is not a rule."""
import datetime, json, os, re, signal, subprocess, sys; hasattr(signal, "SIGPIPE") and signal.signal(signal.SIGPIPE, signal.SIG_DFL)
HERE = os.path.dirname(os.path.abspath(__file__)); UNI = os.path.join(os.path.dirname(HERE), 'db')
ROB = os.path.join(HERE, '..', '..', 'roblox-short-studio', 'db')
DB = {'universal': UNI, **({'roblox': os.path.normpath(ROB)} if os.path.isdir(ROB) else {})}
NEED = dict(mistakes='date severity what cause rule check status', experiments='date question baseline change result verdict', research='date finding source kind confidence', decisions='date what why by status', reviews='date video gate score verdict findings', productions='title status')
OK = dict(severity='P0 P1 P2 P3', kind='verified|repeated pattern|hypothesis|opinion|owner|unverified', confidence='high medium low', verdict='adopted|rejected|inconclusive|running|pass|back|blocked')
PRE = dict(mistakes=('M', 'L'), experiments=('X', 'XR'), research=('R', 'RR'), decisions=('D', 'DR'), reviews=('V', 'V'), productions=('P', 'P'))
path = lambda s, t: os.path.join(DB[s], t + '.json')
def load(s, t): return json.load(open(path(s, t), encoding='utf8')) if os.path.exists(path(s, t)) else []
def save(s, t, rows):
    tmp = path(s, t) + '.tmp'; open(tmp, 'w', encoding='utf8').write('[\n' + ',\n'.join(' ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n'); os.replace(tmp, path(s, t))
ALL = lambda: [(s, t, r) for s in DB for t in NEED for r in load(s, t)]
def pairs(a):
    bad = [x for x in a if '=' not in x]
    if bad: sys.exit(f'write key=value, not: {bad[0]}')
    return {k: (v.split(',') if k == 'see' else v) for k, v in (x.split('=', 1) for x in a)}
def side_branches(root=HERE):
    """Branches on GitHub with work that main does not have: lessons there are invisible to a new chat. No git or no network: say nothing or use what is known."""
    git = lambda *a: subprocess.run(['git', '-C', root, *a], capture_output=True, text=True, timeout=60).stdout
    try:
        git('fetch', '-q', '--prune', 'origin')
        return [b.strip() for b in git('branch', '-r', '--no-merged', 'origin/main').splitlines() if b.strip() and '->' not in b]
    except (OSError, subprocess.TimeoutExpired): return []
def problems(t, r):
    for k in NEED[t].split():
        if r.get(k) in (None, ''): yield f'"{k}" is missing'
    for k, v in OK.items():
        if t != 'productions' and k in r and r[k] not in (v.split('|') if '|' in v else v.split()): yield f'{k}={r[k]!r} is not one of {v}'
    if t == 'mistakes' and not re.fullmatch(r'open|check|fixed|recurring \d+', str(r.get('status'))): yield f"status={r.get('status')!r}: use open, check, fixed or recurring N"
    if t == 'mistakes' and str(r.get('status')).startswith('recurring') and r.get('check') in ('', '-', None): yield 'came back but has no automatic check'
    if t == 'mistakes' and r.get('status') == 'fixed' and not r.get('evidence'): yield 'status=fixed needs evidence=... (which finished video or test shows it?), otherwise status=check'
    if t == 'reviews' and r.get('verdict') == 'pass' and str(r.get('open_p0')) != '0': yield 'verdict=pass needs open_p0=0: no pass with an open P0, whatever the score'
def check():
    seen, bad = {}, []
    for s, t, r in ALL():
        i = r.get('id', '?'); bad += [f'{i}: {p}' for p in problems(t, r)]
        if i in seen: bad.append(f'{i}: used twice')
        seen[i] = 1
    bad += [f"{r['id']}: points to {x}, which does not exist" for _, _, r in ALL() for x in r.get('see', []) if x not in seen]
    n = {t: sum(len(load(s, t)) for s in DB) for t in NEED}; print(', '.join(f'{v} {k}' for k, v in n.items()), '->', 'OK' if not bad else 'PROBLEMS'); [print(' ', b) for b in bad]; return bad
def main(a):
    if not a or a[0] in ('-h', '--help'): sys.exit(__doc__)
    c, a = a[0], a[1:]; today = datetime.date.today().isoformat()
    if c == 'check': sys.exit(1 if check() else 0)
    if c == 'start':
        for b in side_branches(): print(f'NOT IN MAIN: {b} has work that new chats do not see. Tell him and ask whether to put it into main.')
        print('MISTAKES not proven fixed (worst first)'); [print(f"  {r['severity']} {r['id']} [{r['status']}] {r['what'][:110]}\n       -> {r['rule'][:150]}  | check: {r['check'][:70]}") for r in sorted((r for _, t, r in ALL() if t == 'mistakes' and r['status'] != 'fixed' and r['severity'] in ('P0', 'P1')), key=lambda r: (not r['status'].startswith('recurring'), r['severity']))]
        print('DECISIONS in force'); [print(f"  {r['id']} {r['what']}") for _, t, r in ALL() if t == 'decisions' and r['status'] == 'active']
        print('OPEN EXPERIMENTS'); [print(f"  {r['id']} {r['question']} -> {r.get('next', '')}") for _, t, r in ALL() if t == 'experiments' and r['verdict'] in ('inconclusive', 'running')]; return
    if c == 'find': [print(t, json.dumps(r, ensure_ascii=False)) for _, t, r in ALL() if a[0].lower() in json.dumps(r, ensure_ascii=False).lower()]; return
    if c == 'add':
        t, r = a[0], pairs(a[1:]); s = r.pop('scope', 'universal')
        if t not in NEED or s not in DB: sys.exit(f'tables: {" ".join(NEED)}; scopes: {" ".join(DB)}')
        p = PRE[t][s == 'roblox']; n = max([int(x['id'][len(p):]) for _, _, x in ALL() if re.fullmatch(p + r'\d+', x['id'])] or [0]) + 1; r = {'id': f'{p}{n:02}', 'date': today, **({'status': 'open'} if t == 'mistakes' else {'status': 'active'} if t == 'decisions' else {}), **r}; e = list(problems(t, r))
        if e: sys.exit('not saved: ' + '; '.join(e))
        save(s, t, load(s, t) + [r]); print('saved', r['id'], 'in', os.path.relpath(path(s, t))); return
    if c in ('set', 'recur'):
        for s in DB:
            for t in NEED:
                rows = load(s, t); r = next((x for x in rows if x['id'] == a[0]), None)
                if not r: continue
                if c == 'recur': n = int((re.search(r'\d+', r['status']) or [1])[0]) + 1; r.update(status=f'recurring {n}', note=(r.get('note', '') + f' | {today}: {a[1]}').strip(' |')); print(f'{a[0]} came back ({n}). The rule was too weak: "{r["rule"][:120]}". Turn it into a check. Now: {r["check"]}')
                else:
                    k = pairs(a[1:])
                    r.update(k); e = list(problems(t, r))
                    if e: sys.exit('not saved: ' + '; '.join(e))
                save(s, t, rows); print('saved', a[0]); return
        sys.exit('no such id')
    sys.exit(__doc__)
if __name__ == '__main__': main(sys.argv[1:])
