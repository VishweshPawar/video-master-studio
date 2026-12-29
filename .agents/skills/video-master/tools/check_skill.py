#!/usr/bin/env python3
"""Check this skill folder after a change: python3 tools/check_skill.py
Broken references, files nobody mentions, header rules, private paths. Python 3.8+ only."""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
bad = []
files = {p.relative_to(ROOT).as_posix(): p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
docs = {k: p.read_text(encoding='utf-8') for k, p in files.items() if k.endswith('.md')}
top = '|'.join(sorted({k.split('/')[0] for k in files if '/' in k}))
used = set()
for k, t in docs.items():
    for ref in re.findall(rf'(?<![\w/.-])((?:{top})/[\w./-]*\w)', t):
        if ref in files: used.add(ref)
        elif not (ROOT / ref).is_dir(): bad.append(f'{k}: points to missing {ref}')
    for ref, sec in re.findall(r'`([\w/.-]+\.md)`(?: \(?|, )sections? (\d+)', t):
        if ref in docs and not re.search(rf'^## {sec}\. ', docs[ref], re.M): bad.append(f'{k}: {ref} has no section {sec}')
main = docs['SKILL.md']; head = main.split('---')[1]
name, desc = (re.search(rf'^{x}: (.+)$', head, re.M)[1] for x in ('name', 'description'))
if name != ROOT.name: bad.append(f'name "{name}" is not the folder name "{ROOT.name}"')
if not re.fullmatch(r'[a-z0-9-]{1,64}', name): bad.append('name: small letters, digits, hyphens, 64 at most')
if len(desc) > 1024 or re.search('[<>]', desc): bad.append(f'description: {len(desc)} characters, 1024 at most, no angle brackets')
if len(main.splitlines()) > 300: bad.append('SKILL.md is over 300 lines')
listed = ('SKILL.md',)
bad += [f'{k} is mentioned nowhere' for k in files if k not in used and k not in listed and not re.match(r'(examples|db|tools)/', k)]
bad += [f'{k}: private path or address' for k, t in docs.items() if re.search(r'[A-Z]:\\(?!path)|/home/\w|/Users/\w|@gmail', t)]
print('\n'.join(bad) or f'OK: {len(files)} files, {len(used)} referenced, SKILL.md {len(main.splitlines())} lines, description {len(desc)} characters')
sys.exit(bool(bad))
