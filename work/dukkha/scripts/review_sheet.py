#!/usr/bin/env python3
"""Reviewer view of the English dukkha dataset: one row per Pali line with dukkh-/dukh- that has a Sujato / Brahmali
segment, including lines left unchanged. -> argv[1] (CSV)."""
import collections, csv, glob, json, os, re, sqlite3, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
c = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
rows = c.execute("select sutta_id, segment_id, ord, txt from texts where kind='root' order by sutta_id, ord").fetchall()
R = {s: t for _, s, _, t in rows}; seq = collections.defaultdict(list); pos = {}
for su, s, _, _ in rows: seq[su].append(s)
for su, l in seq.items():
    for i, s in enumerate(l): pos[s] = (su, i)
O = {}
for tr in ('sujato', 'brahmali'):
    for s, t in c.execute(f"select segment_id, txt from texts where translator=? and kind='translation'", (tr,)): O[s] = (tr, t.strip())
E = {}
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True): E.update(json.load(open(f)))
A = {json.loads(l)['id']: json.loads(l) for l in open(f'{H}/edited/annotations.jsonl')}
T = json.load(open(f'{H}/edited/terms.json'))
OE = json.load(open(f'{H}/edited/other_editions.json'))['lines']  # dukkha in another edition only
DK = re.compile(r'\S*du(?:k)?kh\S*', re.I)
# result 'open' (owner 2026-12-25, doc 1855bUfmlBXi9YMS8sSh4DTm3YMgHDcc3FOvkYFtvd_Y section 6): the Pali line also names the
# samudaya, nirodha, khaya or anta of dukkha itself, whose reading is not settled. R1 compound, R2 genitive + separate word.
_L = 'a-zāīūṁṃṅñṭḍṇḷ'
OPEN_R1 = re.compile(r'dukk?ha(samuday|nirodh|kkhay)|dukkhassant|dukkhanta(ṁ|gu)')
OPEN_GEN = re.compile(r'dukkhass|dukkhānaṁ|dukkhakkhandhassa')
OPEN_WORD = re.compile(rf'(^|[^{_L}])(samuday|nirodh|khay|antakiriy|antakar|antamakāsi|antagū|(antaṁ|anto|antampi|esevanto)($|[^{_L}]))')
def is_open(pali):
    p = pali.lower()
    return bool(OPEN_R1.search(p) or (OPEN_GEN.search(p) and OPEN_WORD.search(p)))
assert is_open('dukkhanirodhaṁ ariyasaccaṁ') and is_open('evametassa kevalassa dukkhakkhandhassa samudayo hoti')
assert is_open('esevanto dukkhassā') and not is_open('jātipi dukkhā') and not is_open('dukkhante') and not is_open('dukkhassa pahānāya')
NOTDK = re.compile(r'^u?dukkhal|^dukkham(aṁ|āni)$', re.I)  # udukkhala mortar / hinge, dukkhama hard to endure
PF = re.compile(r'pain|discomfort|uncomfortabl', re.I)
def dwords(t): return [w for w in dict.fromkeys(m.group(0).strip('“”‘’—,.;:?!') for m in DK.finditer(t)) if not NOTDK.search(w)]
def show(term):  # the form as a reader sees it: notes in ( ) dropped, or the full phrase they give kept
    def one(x):
        x = re.sub(r' \((?:in compound|×\d+)\)$', '', x.strip())
        m = re.match(r'(.+?) \((?:in compound: )?(.+)\)$', x)
        return m.group(2) if m and m.group(1).split()[-1] in m.group(2) else x
    return ', '.join(one(x) for x in term.split(', '))
def pe(k):  # no dukkha within 3 Pali lines: the line abbreviates a formula (…pe…) that the translator spelled out
    su, i = pos[k]; l = seq[su]
    return not any(DK.search(R[l[j]]) for j in range(max(0, i - 3), min(len(l), i + 4)))
def near(k):  # a neighbouring edited English line (up to 3 away) carries a pain / discomfort form
    su, i = pos[k]; l = seq[su]
    return any(PF.search(E.get(l[j], '')) for j in range(max(0, i - 3), min(len(l), i + 4)) if j != i)
FORM = {'noun': 'noun: pain / discomfort', 'adjective:liable': 'adjective, predicate of a thing: liable to pain',
        'adjective:painful': 'adjective: painful / uncomfortable', 'adjective:subject': 'dukkhadhamma: subject to pain',
        'adverb': 'adverb: uncomfortably', 'dukkhita': 'dukkhī / dukkhita: experiencing pain / uncomfortable', 'sukha': 'sukha in the same line'}
BOOKS = 'dn mn sn an kp dhp ud iti snp vv pv thag thig tha-ap thi-ap bv cp ja pli-tv'.split()
def key(i):
    m = re.match(r'([a-z-]+?)(\d.*)?$', i.split(':')[0]); b = m.group(1)
    return (next((n for n, x in enumerate(BOOKS) if b == x or b.startswith(x)), 99), b, [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', i)])
def ctx(k, d):
    su, i = pos[k]; j = i + d
    return O.get(seq[su][j], ('', ''))[1] if 0 <= j < len(seq[su]) else ''
STR = {}
for s_, (tr_, _) in O.items(): STR.setdefault(s_.split(':')[0], tr_)
out = []
for k in R:
    moved = k in E and k in O and E[k].strip() != O[k][1] and not DK.search(R[k])
    if not moved and k not in OE and (not DK.search(R[k]) or (k not in E and k not in T)): continue
    su = k.split(':')[0]
    tr, orig = O.get(k) or (STR.get(su, ''), ''); ed = E.get(k, '').strip() or orig; words = ', '.join(dict.fromkeys(m.group(0).strip('“”‘’—,.;:?!') for m in DK.finditer(R[k]))); dk = dwords(R[k])
    page = pos[k][0]  # a range sutta (sn35.33-42) scrolls to the line only from its own page with the full segment id
    link = (f'https://test.dhamma.gift/{page}?lang=en&translators=en_{tr}%2Bedited%2Bo#' + (k.split(':')[1] if page == su else k)) if tr else ''
    if k in OE:  # the translation follows MS, which has no dukkha here: the form is shown as for term-only rows
        o = OE[k]; st, form = 'term only: dukkha in another edition, not in the SuttaCentral text', o['en_term']
        words = ', '.join(f"{w} ({o['edition']})" for w in o['words']); sub = f'{ed} [{show(form)}]' if ed else show(form)
    elif not dk and not moved: st, form, sub = 'not dukkha (another word)', '', orig
    elif k in T:
        e = T[k]
        if e.get('not_dukkha'): st, form = 'not dukkha (another word)', ''
        elif not tr: st, form = 'term only: no English translation of this text', e['en_term']
        elif not orig: st, form = 'term only: translator left this line empty (see neighbouring lines)', e['en_term']
        else: st, form = 'term only: no word for dukkha in this line of the translation', e['en_term']
        # every dukkha gets a rendering in the sheet (owner 2026-12-23); the edited translation files stay as they are.
        # empty or missing line: the form alone; a translated line that dropped dukkha: the form appended in [ ]
        sub = (f"{ed} [{show(form)}]" if ed else show(form)) if form else ed  # ed: sukha in the same line may have been swapped
    elif ed != orig:
        st = ('substituted: dukkha is in the abbreviated Pali formula (…pe…)' if pe(k) else 'substituted: dukkha is in the neighbouring Pali line') if moved else 'substituted'; form = '; '.join(FORM.get(x, x) for x in A.get(k, {}).get('change_type', []))
        sub = ed
    elif not PF.search(orig) and orig and near(k):
        st, form, sub = 'unchanged: dukkha is rendered in a neighbouring English line', '', orig
    else:
        st, form, sub = 'unchanged: the translation already fits', '', orig
    a = A.get(k, {}); res = 'not dukkha' if st.startswith('not dukkha') else 'term only' if st.startswith('term only') else a.get('result', 'passed')  # no empty result (owner 2026-12-25)
    pali = R[k].strip() + (f"  [{OE[k]['edition']}: {OE[k]['pali_edition'].strip()}]" if k in OE else '')
    if res == 'passed' and is_open(pali): res = 'open'
    out.append((k, link, pali, words, tr, orig, sub, st, form, ctx(k, -1), ctx(k, 1), ', '.join(a.get('change_type', [])) if ed != orig else '', res))
out.sort(key=lambda r: key(r[0]))
w = csv.writer(open(sys.argv[1], 'w', newline=''))
w.writerow(['ref', 'link', 'pali', 'dukkha words', 'translator', 'translation (original)', 'translation (substituted)',
            'status', 'form required by the Pali', 'translator: previous line', 'translator: next line', 'change type', 'result'])
w.writerows(out)
print(len(out), collections.Counter(r[7] for r in out))
