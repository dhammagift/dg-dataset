#!/usr/bin/env python3
"""Independent check (a non-Gemini model via agy) of a sample of the Gemini swaps: one line per kind of change
(the removed => added words), two for the frequent kinds, so the same swap is not paid for twice.
    python3 scripts/review_sample.py [--model claude-sonnet-5-5-medium] [--size 60]
"""
import argparse, collections, difflib, json, os, random, re, sqlite3, subprocess
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = """
You are an independent reviewer. Another model replaced the translator's word(s) for the Pali dukkha in English
translations (Sujato, Brahmali) by the rules above. For each item you get the Pali line (`pali`, with `pali_next`),
the translator's English `before` and the line `after` the swap.
Check only the swapped words: (1) does `after` say what the Pali says (part of speech, number, who/what is painful,
register by the rules); (2) is it natural English that does not read as "it hurts right now" where the Pali says
"liable to pain"; (3) did anything else change that should not have (other words, tense, meaning). Do not judge the
rules themselves, judge how they were applied. Be strict but do not invent problems.
Do not use any tools. Reply with ONLY a JSON array, same order: {"id", "ok": true/false, "problem": "" or short,
"fix": "" or the corrected English of the changed part only}.

"""
def key(b, a):
    bw, aw = b.split(), a.split(); rem = []; add = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, bw, aw).get_opcodes():
        if op != 'equal': rem += bw[i1:i2]; add += aw[j1:j2]
    n = lambda ws: ' '.join(re.sub(r"[^\w’']", '', w.lower()) for w in ws)
    return n(rem) + ' => ' + n(add)
def sample():
    g = collections.defaultdict(list)
    for l in open(f'{H}/edited/changes.gem.jsonl'):
        r = json.loads(l); g[key(r['before'], r['after'])].append(r)
    random.seed(1); out = []
    for k, v in g.items():
        out += random.sample(v, 2 if len(v) >= 15 else 1)
    c = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
    items = []
    for r in out:
        row = c.execute("select sutta_id, ord from texts where segment_id=? and kind='root'", (r['id'],)).fetchone()
        p = [t for (t,) in c.execute("select txt from texts where sutta_id=? and kind='root' and ord>=? order by ord limit 2", row)] if row else ['', '']
        items.append({'id': r['id'], 'pali': p[0].strip(), 'pali_next': (p[1:] or [''])[0].strip(), 'before': r['before'].strip(), 'after': r['after'].strip()})
    return items
def usage():
    t = subprocess.run(['agy', '-p', '/usage'], cwd=f'{H}/run/empty', capture_output=True, text=True, timeout=120).stdout
    return '; '.join(re.sub(r'\s+', ' ', l.split('\t', 1)[1]).rsplit(' ', 1)[0] for l in t.splitlines() if l.startswith('Claude and GPT'))
def run(model, items, path):
    if os.path.exists(path): return path, 'skip'
    prompt = open(f'{H}/rules/EN_SWAP.md').read() + TASK + json.dumps(items, ensure_ascii=False)
    r = json.loads(subprocess.run(['agy', '-p', prompt, '--model', model, '--output-format', 'json'], cwd=f'{H}/run/empty', capture_output=True, text=True, timeout=1800).stdout)
    if r.get('status') != 'SUCCESS': raise RuntimeError(str(r)[:300])
    t = r['response']; out = json.loads(t[t.index('['):t.rindex(']') + 1])
    if [o['id'] for o in out] != [i['id'] for i in items]: raise RuntimeError(f'{path}: ids differ')
    json.dump({'in': items, 'out': out, 'usage': r.get('usage')}, open(path, 'w'), ensure_ascii=False)
    return path, r.get('usage', {}).get('total_tokens')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--model', default='claude-sonnet-5-5-medium'); a.add_argument('--size', type=int, default=60)
    x = a.parse_args(); items = sample(); print('sample', len(items))
    print('left before:', usage())
    for i in range(0, len(items), x.size):
        try: print(*run(x.model, items[i:i + x.size], f'{H}/run/gem/rv_{i:04d}.out.json'))
        except Exception as e: print('ERROR', e)
    print('left after:', usage())
