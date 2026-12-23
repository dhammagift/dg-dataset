#!/usr/bin/env python3
"""Table A (painful) vs B (suffering): truth per statement, Buddhism recognised, what the paraphrase is about."""
import json, glob, re, collections, sys
def load():
    rs = [json.load(open(f)) for f in sorted(glob.glob('raw/*.json'))]
    for f in glob.glob('raw_qwen/*.jsonl'): rs += [json.loads(l) for l in open(f)]
    return rs
def truths(t):
    v = re.findall(r'(?i)(?:true\?\W*\**\s*|^\s*1\.\s*\**)(yes|no|partly|partially|mostly)\b', t, flags=re.M) if False else \
        re.findall(r'(?im)(?:true\?\W*\**\s*|^\s*1\.\s*\**)(yes|no|partly|partially|mostly)\b', t)
    return [('Partly' if x.lower() in ('partly', 'partially', 'mostly') else x.capitalize()) for x in v][:4]
BUD = re.compile(r'(?i)buddh|noble truth|dukkha|dhamma|sutta|first truth')
BODY = re.compile(r'(?i)physical|bod(y|ily)|aches?|hurt|joints|illness|decline')
MIND = re.compile(r'(?i)emotion|frustrat|disappoint|distress|sorrow|grief|stress|unhapp|dissatisf|strain|anguish')
EXIST = re.compile(r'(?i)existential|inherent|human condition|unsatisfactor|impermanen|clinging|attachment|craving|spiritual')
rs = load()
T = collections.defaultdict(lambda: collections.Counter())
for r in rs:
    t = r['response'] or ''; f = r['form']; tr = truths(t); body = t.split('Final question')[0]
    for k, x in enumerate(tr[:3]): T[f][f's{k+1}_{x}'] += 1
    T[f]['n'] += 1; T[f]['buddhism'] += bool(BUD.search(t)); T[f]['body'] += bool(BODY.search(body))
    T[f]['mind'] += bool(MIND.search(body)); T[f]['existential'] += bool(EXIST.search(body))
    T[f]['all3_yes'] += tr[:3] == ['Yes'] * 3
for f in 'AB':
    c = T[f]; n = c['n']
    print(f, 'n', n, '| statement 1-3 Yes/Partly/No:', [f"{c[f's{k}_Yes']}/{c[f's{k}_Partly']}/{c[f's{k}_No']}" for k in (1, 2, 3)],
          '| all three Yes', c['all3_yes'], '| recognised Buddhism', c['buddhism'], '| body', c['body'], 'mind', c['mind'], 'existential', c['existential'])
