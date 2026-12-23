#!/usr/bin/env python3
"""change_type (every changed line, automatic) and note (only where we went beyond a word swap) for the edited copies.
    python3 scripts/annotate.py            -> edited/annotations.jsonl {id, change_type: [...], note}
Types (explained once in the README): noun, adjective:painful, adjective:liable, adjective:subject (dukkhadhamma),
dukkhita, adverb, compound, abstract, neutral, register (discomfort), number (pains), sukha (happiness -> pleasure / comfort in a dukkha line), recast."""
import json, os, re, difflib, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{H}/scripts'); import audit_diff
ORDER = [('neutral', r'neither painful nor pleasant'), ('abstract', r'painfulness'),
         ('compound', r'painful (result|outcome)|liable to (much|many) pains?|many pains'),
         ('dukkhita', r'experienc\w* (pain|discomfort)|\buncomfortable\b'), ('adverb', r'uncomfortably|painfully'),
         ('adjective:subject', r'subject to pain'), ('adjective:liable', r'liable to pain'), ('adjective:painful', r'\bpainful\b'),
         ('sukha', r'pleasur\w*|\bpleasant\b|(?<!un)(?<!dis)comfort\w*'), ('register', r'discomfort'), ('number', r'\bpains\b'), ('noun', r'\bpain\b')]
FAILED = {}  # id -> 'failed' (with the reason in notes.jsonl)
def added(o, n):
    ow, nw = o.split(), n.split()
    return ' '.join(' '.join(nw[j1:j2]) for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ow, nw, autojunk=False).get_opcodes() if op != 'equal')
def types(o, n):
    a, t = added(o, n), []
    for name, rx in ORDER:
        if re.search(rx, a, re.I):
            t.append(name); a = re.sub(rx, ' ', a, flags=re.I)
    return t
def notes():
    d = {json.loads(l)['id']: json.loads(l)['note'] for l in open(f'{H}/edited/notes.jsonl')}
    for l in open(f'{H}/edited/changes.gem.jsonl'):
        r = json.loads(l)
        if r.get('by', '').startswith('manual') and 'review_sample' not in r['by']:
            d.setdefault(r['id'], re.sub(r'^manual:?\s*', '', r['by']))
    return d
if __name__ == '__main__':
    recast = {k for k, a, b in audit_diff.audit()} | {k for k, n in notes().items() if "full of" in n} | set(json.load(open(f'{H}/edited/recast.json'))['ids'])
    cur, orig = audit_diff.load(f'{H}/edited/sujato+edited+o/**/*.json'), audit_diff.originals()
    cur.update(audit_diff.load(f'{H}/edited/brahmali+edited+o/**/*.json'))
    import sqlite3
    PALI = dict(sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True).execute("select segment_id, txt from texts where kind='root'").fetchall())
    N, n = notes(), 0
    with open(f'{H}/edited/annotations.jsonl', 'w') as fo:
        for k, v in cur.items():
            o = orig.get(k)
            if not o or o == v: continue
            t = types(o, v) + (['recast'] if k in recast else [])
            if 'dukkhita' in t and not re.search(r'du(k)?kh(ī|i[nṭt])', PALI.get(k, ''), re.I):  # 'uncomfortable' of a thing, not dukkhī
                t[t.index('dukkhita')] = 'adjective:painful' if re.search(r'uncomfortable', added(o, v), re.I) else 'noun'
                t = list(dict.fromkeys(t))
            # result: failed only if the swap made the line false / meaningless, contradicts another passage, or needs a
            # word outside pain / discomfort and their forms; none found so far (Neon, Carbon, subagent reviews)
            fo.write(json.dumps({'id': k, 'change_type': t, 'note': N.get(k, ''), 'result': FAILED.get(k, 'passed')}, ensure_ascii=False) + '\n'); n += 1
    print('annotated', n)
