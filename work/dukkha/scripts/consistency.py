#!/usr/bin/env python3
"""Build check_swap/consistency.json: (1) same original English -> different edited English;
(2) clusters of one Pali dukkha form + next word with differing English renderings."""
import collections, glob, json, os, re, sqlite3
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
R = dict(c.execute("select segment_id, txt from texts where kind='root'"))
O = {s: t.strip() for tr in ('sujato', 'brahmali') for s, t in c.execute("select segment_id, txt from texts where translator=? and kind='translation'", (tr,))}
E = {}
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True): E.update({k: v.strip() for k, v in json.load(open(f)).items()})
g = collections.defaultdict(set)
for k, o in O.items():
    if k in E and E[k] != o and len(o) > 25: g[o].add(E[k])
same = [{'orig': o, 'edited': sorted(v)} for o, v in g.items() if len(v) > 1]
W = re.compile(r"\b(pain\w*|discomfort|uncomfortabl\w*|suffer\w*|stress\w*|badly|hurt\w*|sorrow\w*|sad\w*|misery|miserabl\w*|distress\w*|unpleasant\w*|upset|grief\w*)\b", re.I)
D = re.compile(r"(\S*du(?:k)?kh\S*)(\s+\S+)?", re.I)
cl = collections.defaultdict(lambda: collections.defaultdict(list))
for k, p in R.items():
    if k not in E: continue
    for m in D.finditer(p):
        key = re.sub(r'[“”‘’—,.;:?!…]', '', (m.group(1) + (m.group(2) or '')).lower()).strip()
        cl[key][' / '.join(sorted(set(x.lower() for x in W.findall(E[k])))) or '(none)'].append(k)
out = [{'pali': key, 'renderings': {r: {'n': len(v), 'ids': v[:4], 'example': E[v[0]][:200]} for r, v in d.items()}}
       for key, d in cl.items() if len(d) > 1 and sum(len(v) for v in d.values()) >= 3]
json.dump({'same_orig': same, 'clusters': out}, open(f'{H}/check_swap/consistency.json', 'w'), ensure_ascii=False, indent=0)
print('same original -> different edited:', len(same), '| clusters:', len(out))
