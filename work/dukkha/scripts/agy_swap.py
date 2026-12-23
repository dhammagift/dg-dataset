#!/usr/bin/env python3
"""Run the dukkha substitution for one book through the Antigravity CLI (agy, owner's subscription), Claude Sonnet.
Rules: rules/RU_SWAP.md (third-party Russian), rules/EN_SWAP.md (Sujato / Brahmali, where no Russian),
rules/PALI_CHECK.md (no translation). Each item also carries the other editions' readings of the line.

    python3 scripts/agy_swap.py sn [--model claude-sonnet-5-5-high] [--size 40] [--jobs 3]
    -> run/<book>/<kind>_NNN.json (resumable: finished batches are skipped)"""
import argparse, concurrent.futures as cf, gzip, json, os, re, subprocess, sys

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = {'ru': 'RU_SWAP.md', 'en': 'EN_SWAP.md', 'pali': 'PALI_CHECK.md'}
EXTRA = """
## Other editions (all kinds)
`variants` gives this line in the other editions where they differ from the main Pali (`pali`, edition `pali_source`),
`dukkha_in` the editions that have dukkha in this line, `dukkha_counts` how many times each has it.
`dukkha_not_in_main` true: the main Pali has no dukkha here, another edition has it. A translator may have followed
another edition: align the translation with the edition it follows and say which in the note (e.g. «по BJT»).
"""
FIELDS = {'ru': 'id, translator, words, swapped, register, fits, note',
          'en': 'id, en_words, en_swap, register, fits (true / false / null if the English has no word for this dukkha), flag',
          'pali': 'id, words, grammar, ru_word, en_word, fits, note'}


def items(book):
    sk = {x['id']: x for x in json.load(gzip.open(f'{H}/data/skeleton.json.gz'))}
    out = {'ru': [], 'en': [], 'pali': []}
    for l in open(f'{H}/data/swap_input.jsonl'):
        x = json.loads(l)
        if x['book'] != book:
            continue
        s = sk.get(x['id'], {})
        base = {'id': x['id'], 'pali': x['pali'], 'pali_source': x['pali_source'], 'pali_prev': x['pali_prev'][:300],
                'pali_next': x['pali_next'][:300], 'merged_from': x['merged_from'], 'dukkha_not_in_main': x['dukkha_not_in_main'],
                'dukkha_in': s.get('dukkha_in'), 'dukkha_counts': s.get('dukkha_counts') or None, 'variants': s.get('variants') or None}
        if x['base'] == 'ru':
            out['ru'] += [{**base, 'translator': t['translator'], 'ru': t['text']} for t in x['translations']]
        elif x['base'] == 'en':
            t = x['translations'][0]
            out['en'].append({**base, 'translator': t['translator'], 'en': t['text'], 'ru_dg': s.get('ru_dg', '')})
        else:
            out['pali'].append(base)
    return out


def ask(model, prompt):
    p = subprocess.run(['agy', '-p', prompt, '--model', model, '--output-format', 'json'], cwd=f'{H}/run/empty',
                       capture_output=True, text=True, timeout=1800)
    r = json.loads(p.stdout)
    if r.get('status') != 'SUCCESS':
        raise RuntimeError(str(r)[:300])
    t = r['response'].strip()
    t = re.sub(r'^```(?:json)?\s*|\s*```$', '', t)
    return json.loads(t[t.index('['):t.rindex(']') + 1])


def batch(model, kind, batch_items, path):
    rules = open(f'{H}/rules/{RULES[kind]}').read() + EXTRA
    prompt = (f"{rules}\n\n# Task\nApply the rules above to every item of the JSON list below. Decide each item yourself by "
              f"aligning with the Pali. Do not use any tools. Reply with ONLY a JSON array, same order, one object per item, "
              f"fields: {FIELDS[kind]}.\n\n{json.dumps(batch_items, ensure_ascii=False)}")
    for attempt in range(3):
        try:
            out = ask(model, prompt)
            keys = [(x['id'], x.get('translator')) for x in batch_items] if kind == 'ru' else [x['id'] for x in batch_items]
            got = [(y.get('id'), y.get('translator')) for y in out] if kind == 'ru' else [y.get('id') for y in out]
            if got != keys:
                raise ValueError(f'ids differ: {len(got)} vs {len(keys)}')
            json.dump({'model': model, 'via': 'agy', 'in': batch_items, 'out': out}, open(path, 'w'), ensure_ascii=False, indent=1)
            return path, len(out)
        except Exception as e:
            err = e
    return path, f'FAILED: {err}'


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('book'); a.add_argument('--model', default='claude-sonnet-5-5-high')
    a.add_argument('--size', type=int, default=40); a.add_argument('--jobs', type=int, default=3)
    args = a.parse_args()
    d = f'{H}/run/{args.book}'; os.makedirs(d, exist_ok=True); os.makedirs(f'{H}/run/empty', exist_ok=True)
    jobs = []
    for kind, xs in items(args.book).items():
        for n in range(0, len(xs), args.size):
            path = f'{d}/{kind}_{n // args.size + 1:03d}.json'
            if not os.path.exists(path):
                jobs.append((kind, xs[n:n + args.size], path))
    print(len(jobs), 'batches to run', flush=True)
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        for path, res in ex.map(lambda j: batch(args.model, *j), jobs):
            print(os.path.basename(path), res, flush=True)
