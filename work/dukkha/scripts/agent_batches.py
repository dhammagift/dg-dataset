#!/usr/bin/env python3
"""Build agent check batches for rows not yet checked by Claude in their current form (report only).
PF: substituted lines whose (pali, substituted) pair was not in check_swap/pf_*.json;
TF: term-only rows whose (pali, form) pair was not in check_term/tf_*.json;
UC: all 'unchanged' rows (they had only a Gemini check).
Two planted broken items per batch (check_rerun/controls.json) measure attention.
    python3 scripts/agent_batches.py -> check_rerun/{pf,tf,uc}_NN.json"""
import csv, glob, json, os, random, re, sqlite3, collections
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{H}/check_rerun'
R = list(csv.DictReader(open(f'{H}/dataset_lines.csv')))
db = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
def seen(pat, key):
    s = set()
    for f in glob.glob(pat):
        if '_out' not in f: s |= {(it['pali'], it[key]) for it in json.load(open(f))}
    return s
PF, TF = seen(f'{H}/check_swap/pf_[0-9]*.json', 'en_edited'), seen(f'{H}/check_term/tf_[0-9]*.json', 'term')
EN = {r['ref']: r for r in R}
def pali_nb(ref):
    row = db.execute("select sutta_id, ord from texts where kind='root' and segment_id=?", (ref,)).fetchone()
    if not row: return '', ''
    q = "select txt from texts where kind='root' and sutta_id=? and ord {} ? order by ord {} limit 1"
    p = db.execute(q.format('<', 'desc'), row).fetchone(); n = db.execute(q.format('>', 'asc'), row).fetchone()
    return (p[0] if p else ''), (n[0] if n else '')
def ctx(r):
    pp, nn = pali_nb(r['ref'])
    return {'pali': pp, 'en': r['translator: previous line']}, {'pali': nn, 'en': r['translator: next line']}
groups = {'pf': collections.OrderedDict(), 'tf': collections.OrderedDict(), 'uc': collections.OrderedDict()}
for r in R:
    st = r['status']
    if st.startswith('substituted') and (r['pali'], r['translation (substituted)']) not in PF:
        groups['pf'].setdefault((r['pali'], r['translation (substituted)']), []).append(r)
    elif st.startswith('term only') and (r['pali'], r['form required by the Pali']) not in TF:
        groups['tf'].setdefault((r['pali'], r['form required by the Pali']), []).append(r)
    elif st.startswith('unchanged'):
        groups['uc'].setdefault((r['pali'], r['translation (original)']), []).append(r)
def item(kind, rs, i):
    r = rs[0]; prev, nxt = ctx(r)
    d = {'id': f"{r['ref']}#{i}", 'also': [x['ref'] for x in rs[1:]], 'n': len(rs), 'pali': r['pali']}
    if kind == 'pf': d |= {'en_original': r['translation (original)'], 'en_edited': r['translation (substituted)']}
    if kind == 'tf': d |= {'dukkha_words': r['dukkha words'], 'term': r['form required by the Pali'],
                           'translation_of_this_line': r['translation (original)']}
    if kind == 'uc': d |= {'dukkha_words': r['dukkha words'], 'en': r['translation (original)']}
    return d | {'prev': prev, 'next': nxt}
BREAK = [(r'\bpainful\b', 'pleasant'), (r'\bpain\b', 'pleasure'), (r'\bdiscomfort\b', 'happiness'), (r'\buncomfortabl', 'happil')]
def broken(kind, it):
    f = {'pf': 'en_edited', 'tf': 'term', 'uc': 'en'}[kind]
    for a, b in BREAK:
        if re.search(a, it[f]): it[f] = re.sub(a, b, it[f], count=1); return it
rnd = random.Random(7); controls = {}
for kind, g in groups.items():
    items = [item(kind, rs, i) for i, rs in enumerate(g.values())]
    size = 70 if kind != 'uc' else 80; nb = (len(items) + size - 1) // size
    for b in range(nb):
        part = items[b::nb]  # interleave so each batch spans the canon
        pool = [x for x in items if x not in part]
        for c in rnd.sample(pool, 6):
            c = broken(kind, json.loads(json.dumps(c)))
            if c and len([k for k in controls if k.startswith(f'{kind}_{b+1:02d}')]) < 2:
                c['id'] = c['id'].split('#')[0] + f'#{900 + len(controls)}'; c['also'] = []; c['n'] = 1
                part.insert(rnd.randrange(len(part) + 1), c); controls[f"{kind}_{b+1:02d}|{c['id']}"] = True
        json.dump(part, open(f'{O}/{kind}_{b+1:02d}.json', 'w'), ensure_ascii=False, indent=0)
    print(kind, len(items), 'items in', nb, 'batches')
json.dump(sorted(controls), open(f'{O}/controls.json', 'w'), indent=0)
