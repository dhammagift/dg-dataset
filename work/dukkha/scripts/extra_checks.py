#!/usr/bin/env python3
"""Extra checks of the English dukkha table (dataset_lines.csv); no model calls. Writes the lists to checks/.
    python3 scripts/extra_checks.py [path to a bilara-data checkout, branch published]
1 coverage: lines where another edition (SR, BJT, VRI, MS05, PTS) has dukkha and MS, the text Sujato / Brahmali
  translated, has not: not in the table, listed
2 a line with more Pali dukkha words than English pain forms (the translator's 'its origin', repeats, verse), listed
3 the same Pali phrase (one dukkha, its neighbouring words) rendered with pain in one line, discomfort in another
4 'suffering' / 'stress' left anywhere in the edited translations, by kind
5 'translation (original)' = SuttaCentral bilara-data today, and the edited files differ from it only where annotated
6 every link points at the sutta page the line is on (a range sutta takes the full segment id)"""
import collections, csv, glob, gzip, json, os, re, sqlite3, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = f'{H}/checks'; os.makedirs(O, exist_ok=True)
c = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
P, page = {}, {}
for su, s, t in c.execute("select sutta_id, segment_id, txt from texts where kind='root'"): P[s] = t or ''; page[s] = su
E = {}
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True): E.update(json.load(open(f)))
A = {json.loads(l)['id'] for l in open(f'{H}/edited/annotations.jsonl')}
R = list(csv.DictReader(open(f'{H}/dataset_lines.csv'))); D = {r['ref']: r for r in R}
DK = re.compile(r'\S*du(?:k)?kh\S*', re.I); NOT = re.compile(r'^u?dukkhal|^dukkham(aṁ|āni)$', re.I)
def norm(w): return w.strip('“”‘’—,.;:?!…').lower().replace('’ti', '').replace('’', '')
def out(name, head, rows): csv.writer(open(f'{O}/{name}', 'w', newline='')).writerows([head] + rows)

# 1
S = json.load(gzip.open(f'{H}/data/skeleton.json.gz'))
m = [r for r in S if r['kind'] == 'dukkha' and r['id'] not in D]
out('other_editions_only.csv', ('ref', 'dukkha in', 'pali (main edition)', 'MS'), [(r['id'], r['dukkha_in'], r['pali'], P.get(r['id'], '')) for r in m])
print('1 dukkha only in other editions (MS has none), not in the table:', len(m), dict(collections.Counter(r['dukkha_in'] for r in m).most_common(4)))
# 2
EN = re.compile(r'\bpain\w*|discomfort\w*|uncomfortabl\w*', re.I); few = []
for r in R:
    if not r['status'].startswith(('substituted', 'unchanged: the translation')): continue
    p = [w for w in DK.findall(r['pali']) if not NOT.search(norm(w))]; e = EN.findall(r['translation (substituted)'])
    if len(e) < len(p): few.append((r['ref'], len(p), len(e), ' '.join(p), r['translation (substituted)']))
out('fewer_english_forms.csv', ('ref', 'pali dukkha words', 'english forms', 'pali words', 'substituted'), few)
print('2 fewer English forms than Pali dukkha words:', len(few))
# 3
G = collections.defaultdict(list)
for r in R:
    if not r['status'].startswith(('substituted', 'unchanged: the translation')): continue
    t = r['pali'].split(); ix = [i for i, w in enumerate(t) if DK.search(w) and not NOT.search(norm(w))]
    if len(ix) != 1: continue
    i = ix[0]; k = ' '.join([norm(t[i - 1]) if i else '^', norm(t[i]), norm(t[i + 1]) if i + 1 < len(t) else '$'])
    s = r['translation (substituted)'].lower()
    G[k].append((r['ref'], 'discomfort' if re.search('discomfort|uncomfortabl', s) else '', 'pain' if re.search(r'\bpain', s) else '', r['translation (substituted)']))
mixed = [(k,) + x for k, v in G.items() if len({x[1] for x in v}) > 1 and any(x[2] and not x[1] for x in v) for x in v]
out('register_mixed.csv', ('pali phrase', 'ref', 'discomfort', 'pain', 'substituted'), mixed)
print('3 same Pali phrase with pain in one line, discomfort in another:', len({x[0] for x in mixed}), 'phrases,', len(mixed), 'lines')
# 4
BAD = re.compile(r'\bsuffer\w*|unsatisf\w*|\bstress\w*', re.I); left = []
for k, v in E.items():
    mm = BAD.search(v)
    if mm: left.append((k, 'in table' if k in D else 'Pali has dukkha, not in table' if DK.search(P.get(k, '')) else 'no dukkha in the Pali line', mm.group(0).lower(), P.get(k, ''), v))
out('suffering_left.csv', ('ref', 'kind', 'word', 'pali', 'edited'), left)
print('4 suffer / stress left in the edited files:', dict(collections.Counter((x[1], x[2]) for x in left).most_common()))
# 5
if len(sys.argv) > 1:
    SC = {}
    for f in glob.glob(f'{sys.argv[1]}/translation/en/*/**/*.json', recursive=True): SC.update(json.load(open(f)))
    d = [r['ref'] for r in R if r['translator'] and r['translation (original)'].strip() != (SC.get(r['ref']) or '').strip()]
    ch = {k for k, v in E.items() if (SC.get(k) or '').strip() != v.strip()}
    print('5 original differs from SuttaCentral:', len(d), '| edited segments differing from SuttaCentral:', len(ch), 'not annotated:', len(ch - A))
else: print('5 skipped: give a bilara-data checkout')
# 6
bad = []
for r in R:
    if not r['link']: continue
    mm = re.match(r'https://test\.dhamma\.gift/([^?]+)\?lang=en&translators=en_(\w+)%2Bedited%2Bo#(.+)$', r['link'])
    su = r['ref'].split(':')[0]
    if not mm or mm.group(1) != page.get(r['ref']) or mm.group(2) != r['translator'] or mm.group(3) != (r['ref'].split(':')[1] if mm.group(1) == su else r['ref']): bad.append(r['ref'])
print('6 links not pointing at their line:', len(bad), bad[:5])
