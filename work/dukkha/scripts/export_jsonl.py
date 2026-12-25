#!/usr/bin/env python3
"""Export dataset_lines.csv (the reviewer table) to data/dukkha_en.jsonl, one JSON record per Pali segment.

    python3 export_jsonl.py PALI_ROOT   (sc_bilara_data/root/pli/ms)
Edition data (dukkha_in, dukkha_counts, variants) comes from data/skeleton.json.gz (scripts/skeleton.py).
"""
import ast, csv, glob, gzip, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(W))
STATUS = {'substituted': 'swapped', 'unchanged': 'unchanged', 'term only': 'term_only', 'not dukkha': 'not_dukkha'}

def norm(s):  # spelling-level differences between editions are not variants
    s = s.lower().replace('ṃ', 'ṁ').replace('ŋ', 'ṁ')
    return re.sub(r'[^a-zāīūṁṅñṭḍṇḷ]', '', s)

roots = {}
for p in glob.glob(os.path.join(sys.argv[1], '**', '*_root-pli-ms.json'), recursive=True):
    d = json.load(open(p, encoding='utf-8')); keys = list(d)
    for i, k in enumerate(keys):
        roots[k] = (d[keys[i-1]].strip() if i else '', d[k].strip(), d[keys[i+1]].strip() if i+1 < len(keys) else '')
sk = {r['id']: r for r in json.load(gzip.open(os.path.join(W, 'data', 'skeleton.json.gz')))}

out = open(os.path.join(REPO, 'data', 'dukkha_en.jsonl'), 'w', encoding='utf-8'); n = 0
for r in csv.DictReader(open(os.path.join(W, 'dataset_lines.csv'), encoding='utf-8')):
    sid = r['ref']; prev, pali, nxt = roots.get(sid, ('', '', ''))
    s = sk.get(sid, {})
    lit = lambda v: ast.literal_eval(v) if isinstance(v, str) and v else (v or {})  # skeleton.py stores some dicts as repr
    eds, counts = lit(s.get('editions')), lit(s.get('dukkha_counts'))
    ms = eds.get('MS', pali)
    clean = lambda t: re.sub(r'\s*(\|\|\s*)+\d*\s*$|\s*\|\|\s*', ' ', t).strip()  # PTS verse markers and numbers
    variants = {e: clean(t) for e, t in eds.items() if e != 'MS' and t and norm(clean(t)) != norm(ms)}
    dukkha_in = [e.strip() for e in s.get('dukkha_in', '').split(',') if e.strip()]
    status = STATUS[next(k for k in STATUS if r['status'].startswith(k))]
    words = [w.strip() for w in r['dukkha words'].split(',') if w.strip()]
    rec = {
        'segment_id': sid,
        'url': r['link'],
        'pali': re.sub(r'\s+\[[A-Z, ]+: .*\]$', '', r['pali'], flags=re.S).strip(),  # the table's MS text; PALI_ROOT gives only the neighbours
        'pali_prev': prev, 'pali_next': nxt,
        'dukkha_words': words,
        'dukkha_in': dukkha_in,
        'dukkha_counts': counts if len(set(counts.values())) > 1 else {},
        'dukkha_not_in_main': status == 'term_only' and 'another edition' in r['status'],
        'variants': variants,
        'translator': r['translator'] or None,
        'baseline_en': r['translation (original)'],
        # term-only rows: the translation stays as published, the term is given in term_en
        'edited_en': r['translation (substituted)'] if status == 'swapped' else r['translation (original)'],
        'baseline_en_prev': r['translator: previous line'], 'baseline_en_next': r['translator: next line'],
        'status': status,
        'status_detail': r['status'].split(': ', 1)[1] if ': ' in r['status'] else '',
        'change_type': [t.strip() for t in r['change type'].split(',') if t.strip()],
        'term_en': r['form required by the Pali'] if status == 'term_only' else None,
        'result': r['result'].replace(' ', '_'),  # passed / open / failed / term_only / not_dukkha
    }
    out.write(json.dumps(rec, ensure_ascii=False) + '\n'); n += 1
print(n, 'records')
