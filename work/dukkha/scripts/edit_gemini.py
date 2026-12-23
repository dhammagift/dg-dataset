#!/usr/bin/env python3
"""Gemini (agy, owner's subscription) pass over edited/todo.jsonl: the lines the template could not decide.
    python3 edit_gemini.py --from 0 --count 100 [--size 50] [--model gemini-4-neon-medium]
-> run/gem/b_<from>_<to>.out.json (resumable). Nothing is written into the edited copies here."""
import argparse, concurrent.futures as cf, json, os, re, subprocess
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = """

# Task (this run: dukkha ONLY)
Each item: `id`, `en` (the translator's English, already partly edited: phrases with "pain" / "liable to pain" /
"neither painful nor pleasant" are done, leave them), `pali` (the Pali of the segment and of any segments merged into it).
Replace every remaining English word that renders dukkha (suffering, suffer, ill, miserable, unhappy, stress, hard,
sad, neutral …) by the rules above. Where the translator already has "painful" as a predicate ("form is painful"), check
it by the rules: a thing or the first-truth list → "liable to pain"; an experience → "painful" stays. Words that render
another Pali word (vedayati "suffer", gilāna "sick", soka, domanassa, upāyāsa) stay. Do NOT touch sukha (happiness, happy, bliss stay as they are in this run) and do not touch any other
word. Do not use any tools. Reply with ONLY a JSON array, same order, one object per item: {"id", "en_words": the
replaced word(s), "en_swap": the full line after the change, "grammar": short note: the Pali form and its part of
speech, "fits": true/false, "flag": "" or a short note}.

"""
def run(model, items, path):
    if os.path.exists(path): return path, 'skip'
    prompt = open(f'{H}/rules/EN_SWAP.md').read() + TASK + json.dumps(items, ensure_ascii=False)
    p = subprocess.run(['agy', '-p', prompt, '--model', model, '--output-format', 'json'], cwd=f'{H}/run/empty',
                       capture_output=True, text=True, timeout=1800)
    r = json.loads(p.stdout)
    if r.get('status') != 'SUCCESS': raise RuntimeError(str(r)[:300])
    t = r['response']; out = json.loads(t[t.index('['):t.rindex(']') + 1])
    if [o['id'] for o in out] != [i['id'] for i in items]: raise RuntimeError(f'{path}: ids differ')
    json.dump({'in': items, 'out': out, 'usage': r.get('usage')}, open(path, 'w'), ensure_ascii=False)
    return path, r.get('usage', {}).get('total_tokens')
def usage():
    """Gemini limits left, from agy's own /usage (no model call)."""
    try:
        out = subprocess.run(['agy', '-p', '/usage'], cwd=f'{H}/run/empty', capture_output=True, text=True, timeout=60).stdout
        return '; '.join(f"{l.split(chr(9))[1].replace(' Limit Remaining', '')}: {l.split(chr(9))[2]}" for l in out.splitlines() if l.startswith('Gemini'))
    except Exception as e: return f'usage n/a ({e})'
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--from', dest='start', type=int, default=0); a.add_argument('--count', type=int, default=100)
    a.add_argument('--size', type=int, default=50); a.add_argument('--model', default='gemini-4-neon-medium'); a.add_argument('--jobs', type=int, default=2); a.add_argument('--queue', default='todo.jsonl')
    x = a.parse_args()
    qf = f'{H}/edited/{x.queue}'
    todo = (json.load(open(qf)) if qf.endswith('.json') else [json.loads(l) for l in open(qf)])[x.start:x.start + x.count]
    cur = {}  # the copy as it is now (later template passes may have changed a line since todo.jsonl was written)
    import glob
    for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True): cur.update(json.load(open(f)))
    for t in todo: t['en'] = cur.get(t['id'], t['en'])
    jobs = [(todo[i:i + x.size], f'{H}/run/gem/' + (x.queue.split('.')[0].replace('queue', 'q') + '_' if x.queue != 'todo.jsonl' else 'b_') + f'{x.start + i:04d}_{x.start + i + len(todo[i:i + x.size]):04d}.out.json') for i in range(0, len(todo), x.size)]
    print('Gemini left before:', usage())
    with cf.ThreadPoolExecutor(x.jobs) as ex:
        for f in cf.as_completed([ex.submit(run, x.model, it, p) for it, p in jobs]):
            try: print(*f.result())
            except Exception as e: print('ERROR', e)
    print('Gemini left after:', usage())
