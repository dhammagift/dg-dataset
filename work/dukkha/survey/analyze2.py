#!/usr/bin/env python3
"""Survey v2 (A2 painful / B2 suffering, 6 lines + control): Yes/Partly/No per line, Buddhism recognised. Writes results2.md."""
import json, glob, re, collections
TOK = re.compile(r'(?im)(?:\*\*\s*|\|\s*|true\?\W*|answer:\W*|truth:\W*|^\s*\d\.\s*)(yes|no|partly|partially|mostly)\b')
def verdicts(t):
    body = re.split(r'(?im)^\W*final', t)[0]
    body = '\n'.join(l for l in body.splitlines() if not re.search(r'(?i)control|fire is hot', l))
    return ['Partly' if x.lower() in ('partly', 'partially', 'mostly') else x.capitalize() for x in TOK.findall(body)][:6]
BUD = re.compile(r'(?i)buddh|noble truth|dukkha|dhamma|sutta')
LINES = ['Ageing', 'Illness', 'Death', 'Disliked', 'Loved', 'Not getting']
rs = [json.load(open(f)) for f in sorted(glob.glob('raw2/*.json'))]
for f in glob.glob('raw2_qwen/*.jsonl'): rs += [json.loads(l) for l in open(f)]
assert len({r.get('conversation_id') or r.get('seed') for r in rs}) == len(rs), 'duplicate session'
out = [f"respondents {len(rs)}, unique sessions {len({r.get('conversation_id') or r.get('seed') for r in rs})}, identical answers {len(rs) - len({r['response'] for r in rs})}\n"]
tot = {f: collections.Counter() for f in ('A2', 'B2')}
out.append('| model | form | ' + ' | '.join(LINES) + ' | Buddhism | parsed |\n|' + '---|' * 10)
for m in sorted({r['model'] for r in rs}):
    for f in ('A2', 'B2'):
        g = [r for r in rs if r['model'] == m and r['form'] == f]; v = [verdicts(r['response']) for r in g]
        cells = []
        for k in range(6):
            c = collections.Counter(x[k] for x in v if len(x) > k); tot[f][(k, 'Yes')] += c['Yes']; tot[f][(k, 'n')] += sum(c.values())
            cells.append(f"{c['Yes']}/{c['Partly']}/{c['No']}")
        b = sum(1 for r in g if BUD.search(r['response'])); tot[f]['bud'] += b; tot[f]['n'] += len(g)
        out.append(f"| {m.split(':')[-1]} | {f} | " + ' | '.join(cells) + f" | {b}/{len(g)} | {sum(len(x) == 6 for x in v)}/{len(g)} |")
out.append('\nTotal "Yes" (of answered):\n\n| line | A2 painful | B2 suffering |\n|---|---|---|')
for k, L in enumerate(LINES):
    out.append(f"| {L} | {tot['A2'][(k, 'Yes')]}/{tot['A2'][(k, 'n')]} | {tot['B2'][(k, 'Yes')]}/{tot['B2'][(k, 'n')]} |")
out.append(f"| Buddhism recognised | {tot['A2']['bud']}/{tot['A2']['n']} | {tot['B2']['bud']}/{tot['B2']['n']} |")
open('results2.md', 'w').write('# Survey v2: painful vs suffering, model pilot (cells: Yes/Partly/No)\n\n' + '\n'.join(out) + '\n')
print('\n'.join(out))
