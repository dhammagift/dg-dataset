"""Skeleton of the dukkha dataset: every line of layers 1-3 where any of five editions has dukkh-/dukh-."""
import json, glob, os, re, collections, unicodedata, difflib
S = '/tmp/claude-0/-home-user-offline-data/eaa7c866-0c95-5f6e-bcf5-556a05d50051/scratchpad'
MS = S + '/src/bilara-data/root/pli/ms'
DG = S + '/wt-main/dhammagift'
SC = S + '/scru/sc_bilara_data/translation'
ORDER = ['th', 'bjt', 'my', 'mso', 'pts']          # main text: Thai, then BJT, CST, MS 2005, PTS
NAME = {'th': 'SR', 'bjt': 'BJT', 'my': 'VRI', 'mso': 'MS05', 'pts': 'PTS', 'ms': 'MS'}
L1 = ('dn', 'mn', 'sn', 'an', 'snp'); L2 = ('ud', 'iti', 'ja', 'dhp', 'thag', 'thig', 'kp'); L3 = ('vv', 'pv', 'tha-ap', 'thi-ap', 'bv', 'cp')
def layer(s):
    if s.startswith('pli-tv'): return 1
    if s.startswith(('tha-ap', 'thi-ap')): return 3
    b = re.match(r'[a-z]+', s).group(0)
    return 1 if b in L1 else 2 if b in L2 else 3 if b in L3 else 0
def book(s):
    if s.startswith('pli-tv'): return 'vinaya'
    if s.startswith(('tha-ap', 'thi-ap')): return s[:6]
    return re.match(r'[a-z]+', s).group(0)
D = re.compile(r'dukk?h', re.I)
NOT = re.compile(r'udukkhal|dukkham(?!asukh)', re.I)   # udukkhala mortar; dukkhama hard to bear
def has(t): return bool(D.search(t or ''))
def kind(k, texts):
    if re.search(r'^0\.|(^|\.)0$', k.split(':')[1]): return 'heading'
    words = [w for t in texts for w in re.findall(r'\S*dukk?h\S*', t or '', re.I)]
    return 'dukkha' if any(not NOT.search(w) for w in words) else 'not-dukkha'
def norm(t): return re.sub(r'[^a-zāīūṁṅñṭḍṇḷ]', '', (t or '').lower().replace('ṃ', 'ṁ'))
def load_tr(pattern):
    out = {}
    for f in glob.glob(pattern, recursive=True):
        tr = os.path.basename(f).split('_translation-')[-1][:-5]
        for k, v in json.load(open(f)).items():
            if v and v.strip(): out.setdefault(k, (v.strip(), tr))
    return out
ru_dg = load_tr(DG + '/translation/ru/**/*.json')
ru_pure = load_tr(DG + '/translation/ru_other/**/*.json')
en_dg = load_tr(DG + '/translation/en/**/*.json')
en_other = {}
for pref in ['thanissaro', 'bodhi', 'anandajoti', 'burlingame']:
    for k, v in load_tr(DG + f'/translation/en_other/**/*translation-en-{pref}*.json').items(): en_other.setdefault(k, v)
en_sc = load_tr(SC + '/en/**/*.json')
rows = []
for f in sorted(glob.glob(MS + '/**/*.json', recursive=True)):
    ms = json.load(open(f)); keys = list(ms)
    if not keys: continue
    s = keys[0].split(':')[0]
    if not layer(s): continue
    rel = os.path.relpath(f, MS)
    ed = {}
    for e in ORDER:
        p = os.path.join(DG, 'root/pli', e, rel.replace('root-pli-ms', 'root-pli-' + e))
        ed[e] = json.load(open(p)) if os.path.exists(p) else {}
    for i, k in enumerate(keys):
        texts = {e: (ed[e].get(k) or '').strip() for e in ORDER}; texts['ms'] = ms[k].strip()
        if not any(has(t) for t in texts.values()): continue
        main = next((e for e in ORDER if texts[e]), 'ms')
        def at(j):
            if not 0 <= j < len(keys): return ''
            return (ed[main].get(keys[j]) or ms[keys[j]] if main != 'ms' else ms[keys[j]]).strip()
        var = []
        for e in ['bjt', 'my', 'mso', 'ms', 'pts', 'th']:
            if e == main or not texts[e]: continue
            a, b = norm(texts[e]), norm(texts[main])
            if a == b: continue
            dw = lambda t: sorted(norm(w) for w in re.findall(r'\S*dukk?h\S*', t, re.I))
            if dw(texts[e]) != dw(texts[main]) or difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() < 0.85:
                var.append(f'{NAME[e]}: {texts[e]}')
        rows.append({
            'id': k, 'layer': layer(s), 'book': book(s), 'kind': kind(k, texts.values()),
            'pali': texts[main], 'pali_source': NAME[main],
            'pali_prev': at(i - 1), 'pali_next': at(i + 1),
            'dukkha_in': ', '.join(NAME[e] for e in ORDER + ['ms'] if has(texts[e])),
            'dukkha_not_in_main': not has(texts[main]),
            'variants': ' | '.join(var),
            'editions': {NAME[e]: texts[e] for e in ORDER + ['ms']},
            'ru_dg': ru_dg.get(k, ('', ''))[0], 'ru_dg_translator': ru_dg.get(k, ('', ''))[1],
            'ru_pure': ru_pure.get(k, ('', ''))[0], 'ru_pure_translator': ru_pure.get(k, ('', ''))[1],
            'en_dg': en_dg.get(k, ('', ''))[0],
            'en_other': en_other.get(k, ('', ''))[0], 'en_other_translator': en_other.get(k, ('', ''))[1],
            'en_sc': en_sc.get(k, ('', ''))[0], 'en_sc_translator': en_sc.get(k, ('', ''))[1],
            'link': f'https://dhamma.gift/{k}?lang=ru'})
json.dump(rows, open(S + '/ds/skeleton.json', 'w'), ensure_ascii=False, indent=0)
c = collections.Counter((r['layer'], r['kind']) for r in rows)
print(len(rows)); [print(x, c[x]) for x in sorted(c)]
print('main source', collections.Counter(r['pali_source'] for r in rows))
print('dukkha not in main', sum(r['dukkha_not_in_main'] for r in rows))
print('with variants', sum(bool(r['variants']) for r in rows))
print('ru_dg', sum(bool(r['ru_dg']) for r in rows), 'ru_pure', sum(bool(r['ru_pure']) for r in rows), 'no ru', sum(not r['ru_dg'] and not r['ru_pure'] for r in rows))
print('en_dg', sum(bool(r['en_dg']) for r in rows), 'en_other', sum(bool(r['en_other']) for r in rows), 'en_sc', sum(bool(r['en_sc']) for r in rows))
print(collections.Counter(r['book'] for r in rows).most_common())
