#!/usr/bin/env python3
"""run/<book>/*.json -> CSV + private review page f3.dhamma.gift/review/dukkha/<book>/"""
import csv, glob, json, os, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
book = sys.argv[1]
fv = lambda f: {True: 'fits', False: 'breaks', None: 'no word in translation → Pali check'}.get(f, str(f))

def var(x):
    out = ['dukkha in: ' + str(x.get('dukkha_in') or '')]
    if x.get('dukkha_not_in_main'): out.append('not in the main edition')
    if x.get('dukkha_counts'): out.append('dukkha count by edition: ' + json.dumps(x['dukkha_counts'], ensure_ascii=False))
    if x.get('variants'): out.append(x['variants'])
    return '\n'.join(out)

rows = []
for f in sorted(glob.glob(f'{H}/run/{book}/*.json')):
    b = json.load(open(f)); kind = os.path.basename(f).split('_')[0]
    for x, y in zip(b['in'], b['out']):
        link = f"https://dhamma.gift/{x['id']}?lang=" + ('en' if kind == 'en' else 'ru')
        if kind == 'ru':
            rows.append([x['id'], link, 'ru: ' + x['translator'], x['pali'], x['ru'], y.get('swapped', ''), y.get('words', ''), y.get('register', ''), fv(y.get('fits')), y.get('note', ''), var(x)])
        elif kind == 'en':
            rows.append([x['id'], link, 'en: ' + x['translator'], x['pali'], x['en'], y.get('en_swap', ''), y.get('en_words', ''), y.get('register', ''), fv(y.get('fits')), y.get('flag', ''), var(x)])
        else:
            rows.append([x['id'], link, 'Pali only', x['pali'], '', f"{y.get('ru_word', '')} / {y.get('en_word', '')}", y.get('words', ''), y.get('grammar', ''), fv(y.get('fits')), y.get('note', ''), var(x)])
key = lambda r: [int(n) if n.isdigit() else n for n in __import__('re').split(r'(\d+)', r[0])]
rows.sort(key=key)
S = f'/var/www/dg-review/dukkha_{book}.csv'
with open(S, 'w', newline='', encoding='utf-8-sig') as fp:
    w = csv.writer(fp); w.writerow(['id', 'ссылка', 'источник', 'пали', 'перевод', 'после замены', 'слово dukkha', 'регистр / грамматика', 'итог', 'примечание', 'разночтения изданий']); w.writerows(rows)
subprocess.run(['python3', '/var/www/dg-review/build_dukkha.py', S, f'/var/www/dg-review/dukkha/{book}'], check=True)
