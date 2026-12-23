#!/usr/bin/env python3
"""Sample outputs -> one CSV -> private review page (f3.dhamma.gift/review/dukkha/)."""
import json, csv, os, subprocess, gzip
H = os.path.dirname(os.path.abspath(__file__))
S = '/var/www/dg-review/dukkha_proba.csv'
fv = lambda f: {True: 'fits', False: 'breaks', None: 'no word in translation → Pali check'}[f]
L = lambda n: json.load(open(os.path.join(H, n)))
SK = {x['id']: x for x in json.load(gzip.open(os.path.join(H, '..', 'data', 'skeleton.json.gz')))}
def var(i):
    x = SK.get(i, {}); out = []
    d = x.get('dukkha_in')
    if d: out.append('dukkha in: ' + (', '.join(d) if isinstance(d, list) else str(d)))
    if x.get('dukkha_counts'): out.append('dukkha count by edition: ' + json.dumps(x['dukkha_counts'], ensure_ascii=False))
    v = x.get('variants') or x.get('edition_variants')
    if v: out.append(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
    return '\n'.join(out)
rows = []
for x, y in zip(L('in_ru.json'), L('out_ru.json')):
    rows.append([x['id'], f"https://dhamma.gift/{x['id']}?lang=ru", 'ru: ' + x['translator'], x['pali'], x['ru'], y['swapped'], y['words'], y['register'], fv(y['fits']), y['note'], var(x['id'])])
for x, y in zip(L('in_en.json'), L('out_en.json')):
    rows.append([x['id'], f"https://dhamma.gift/{x['id']}?lang=en", 'en: ' + x['translator'], x['pali'], x['en'], y['en_swap'], y['en_words'], y['register'], fv(y.get('fits')), y.get('flag', ''), var(x['id'])])
for x, y in zip(L('in_pali.json'), L('out_pali.json')):
    rows.append([x['id'], f"https://dhamma.gift/{x['id']}?lang=ru", 'Pali only', x['pali'], '', y['ru_word'] + ' / ' + y['en_word'], y['words'], y['grammar'], fv(y['fits']), y['note'], var(x['id'])])
with open(S, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['id', 'ссылка', 'источник', 'пали', 'перевод', 'после замены', 'слово dukkha', 'регистр / грамматика', 'итог', 'примечание', 'разночтения изданий']); w.writerows(rows)
subprocess.run(['python3', '/var/www/dg-review/build_dukkha.py', S, '/var/www/dg-review/dukkha'], check=True)
