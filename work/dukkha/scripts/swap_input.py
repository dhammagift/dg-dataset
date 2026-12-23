#!/usr/bin/env python3
"""For every dukkha line of the skeleton, pick the existing translations to run the substitution on (owner 2026-12-09):
all third-party Russian translations of the line; if there is none, Sujato (suttas) / Brahmali (Vinaya); if neither,
Pali only. A translator who merged the line into a neighbouring segment leaves it empty: then the nearest preceding
non-empty segment of the same text is used and `merged_from` says which. Never Bodhi, Thanissaro, or our own translations.

    python3 scripts/swap_input.py [--db /var/www/dg-node-test/dg.db] > data/swap_input.jsonl
"""
import argparse, collections, gzip, json, os, sqlite3, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RU_SKIP = {'o', 'gemini', 'ai'}          # our own translation, machine translations
EN_OK = {'sujato', 'brahmali'}            # CC0; Bodhi is ND, Thanissaro the owner leaves out
BACK = 30                                 # how far back to look for a merged segment (Sujato merges up to ~20 lines)


def ru_ok(tr):
    return tr not in RU_SKIP and '+edited' not in tr


def main(db):
    rows = [x for x in json.load(gzip.open(os.path.join(HERE, 'data', 'skeleton.json.gz'))) if x['kind'] == 'dukkha']
    c = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    order = collections.defaultdict(list)                 # text -> [segment ids in order]
    tr = collections.defaultdict(dict)                    # segment -> {(lang, translator): txt}
    for sid, seg, kind, lang, t, txt in c.execute("SELECT sutta_id, segment_id, kind, lang, translator, txt FROM texts ORDER BY sutta_id, ord"):
        if kind == 'root':
            order[sid].append(seg)
        elif kind == 'translation' and (txt or '').strip() and ((lang == 'ru' and ru_ok(t)) or (lang == 'en' and t in EN_OK)):
            tr[seg][(lang, t)] = txt.strip()
    pos = {seg: (sid, i) for sid, segs in order.items() for i, seg in enumerate(segs)}

    def find(seg, want):
        """translations of seg matching want(lang, translator), else of the nearest preceding segment that has them"""
        sid, i = pos.get(seg, (None, None))
        for back in range(0, min(BACK, i) + 1 if sid else 1):
            s = order[sid][i - back] if sid else seg
            got = {k: v for k, v in tr.get(s, {}).items() if want(*k)}
            if got:
                return got, (s if back else None)
        return {}, None

    out = collections.Counter()
    for x in rows:
        rec = {'id': x['id'], 'book': x['book'], 'layer': x['layer'], 'pali': x['pali'], 'pali_source': x['pali_source'],
               'pali_prev': x.get('pali_prev', ''), 'pali_next': x.get('pali_next', ''),
               'dukkha_not_in_main': x.get('dukkha_not_in_main', False)}
        got, merged, base = {}, None, 'pali'
        for lang in ORDER:
            got, merged = find(x['id'], lambda l, t: l == lang)
            if got:
                base = lang
                break
        rec['base'] = base
        rec['merged_from'] = merged
        rec['translations'] = [{'lang': l, 'translator': t, 'text': v} for (l, t), v in sorted(got.items())]
        out[base] += 1
        print(json.dumps(rec, ensure_ascii=False))
    print(dict(out), file=sys.stderr)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--db', default='/var/www/dg-node-test/dg.db')
    a.add_argument('--first', default='ru', help='ru: Russian, else Sujato/Brahmali; en: Sujato/Brahmali only (owner 2026-12-09: the article goes in English)')
    args = a.parse_args()
    ORDER = ('ru', 'en') if args.first == 'ru' else ('en',)
    main(args.db)
