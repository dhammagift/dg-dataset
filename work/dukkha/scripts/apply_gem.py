#!/usr/bin/env python3
"""Write reviewed Gemini results (run/gem/b_*.out.json) into the edited copies. A line is written only if the copy still
holds exactly the text Gemini saw; every write is logged to edited/changes.gem.jsonl. FIX: hand corrections after review."""
import json, glob, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = {'an1.314:1.1': ('harmful, and to pain.', 'harmful, and painful.'), 'an1.314:1.7': ('harmful, and to pain.', 'harmful, and painful.')}
res = {}
for f in sorted(glob.glob(f'{H}/run/gem/b_*.out.json') + glob.glob(f'{H}/run/gem/q[0-9]_*.out.json')):
    b = json.load(open(f))
    for x, y in zip(b['in'], b['out']):
        t = y['en_swap']
        if x['id'] in FIX: t = t.replace(*FIX[x['id']])
        res[x['id']] = (x['en'], t)
n = skipped = 0
log = open(f'{H}/edited/changes.gem.jsonl', 'a')
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True):
    d = json.load(open(f)); ch = False
    for s in d.keys() & res.keys():
        before, after = res[s]
        if d[s] == before and after != before:
            d[s] = after; ch = True; n += 1
            log.write(json.dumps({'id': s, 'before': before, 'after': after, 'by': 'gemini-4-neon-medium'}, ensure_ascii=False) + '\n')
        elif d[s] != after: skipped += 1
    if ch: json.dump(d, open(f, 'w'), ensure_ascii=False, indent=2)
print('written', n, '| skipped (copy changed since)', skipped)
# First-truth list is one form, "liable to pain" (owner 2026-12-10): a model may have used "painful" for some items
import re, sqlite3
FT = re.compile(r'(jāti|jarā|byādhi|maraṇam|upāyāsā|sampayogo|vippayogo|labhati tam)pi dukkh', re.I)
root = dict(sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True).execute("select segment_id, txt from texts where kind='root' and txt like '%pi dukkh%'"))
m = 0
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True):
    d = json.load(open(f)); ch = False
    for s_, t in d.items():
        if FT.search(root.get(s_, '')):
            new = t  # retired 2026-12-21: the owner moved the first-truth list to "painful" (scripts/apply_check_swap.py)
            if new != t:
                d[s_] = new; ch = True; m += 1
                log.write(json.dumps({'id': s_, 'before': t, 'after': new, 'by': 'first-truth list: one form'}, ensure_ascii=False) + '\n')
    if ch: json.dump(d, open(f, 'w'), ensure_ascii=False, indent=2)
print('first-truth list fixed', m)
# dukkhavipāka / dukkhudraya: the adjective "painful result / outcome" (owner 2026-12-10), whatever the model wrote
VR = [(r'\bresulting in (?:pain|suffering) and future rebirth', 'with a painful result, and leading to future rebirth'),
      (r'\bwith pain as (its|their) outcome and result', r'with a painful outcome and result'),
      (r'\b(has|have) pain as (?:its )?outcome', r'\1 a painful outcome'), (r'\bwhose outcome is pain\b', 'whose outcome is painful'),
      (r'\bresults in future pain\b', 'has a painful result in the future'), (r'\bresult in future pain\b', 'have a painful result in the future'),
      (r'\bresults in (?:pain|suffering)\b', 'has a painful result'), (r'\bresult in (?:pain|suffering)\b', 'have a painful result')]
VROOT = dict(sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True).execute("select segment_id, txt from texts where kind='root' and (txt like '%dukkhavipāk%' or txt like '%dukkhudray%')"))
m = 0
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True):
    d = json.load(open(f)); ch = False
    for s_, t in d.items():
        if s_ in VROOT:
            new = t
            for a, b in VR: new = re.sub(a, b, new)
            if new != t:
                d[s_] = new; ch = True; m += 1
                log.write(json.dumps({'id': s_, 'before': t, 'after': new, 'by': 'dukkhavipāka: painful result'}, ensure_ascii=False) + '\n')
    if ch: json.dump(d, open(f, 'w'), ensure_ascii=False, indent=2)
print('painful result fixed', m)
