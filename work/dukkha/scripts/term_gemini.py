#!/usr/bin/env python3
"""Gemini (agy) pass for the lines where the text itself is not changed: the dukkha line has no word for it in the
English (abbreviated, merged, idiom) or no English at all. Only the fitting term is given, in the Pali's form.
    python3 term_gemini.py --from 0 --count 300   -> run/gem/t_<from>_<to>.out.json"""
import argparse, concurrent.futures as cf, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edit_gemini import usage, H
import subprocess
TASK = """

# Task: the term only, no translation
Each item is a Pali line with dukkha (`pali`, with `pali_prev` / `pali_next`). `kind` says why the text is not edited:
"no word in the translation" (the English `en` has no word for this dukkha: abbreviated, merged into a neighbouring
line, or an idiom) or "no translation". `dukkha_in` lists the editions that have dukkha in this line, `variants` gives
the other editions' text where it differs from the main Pali. Where the main Pali has no dukkha here (abbreviated with
…pe…, or only another edition has it), give the term for the dukkha of the edition that has it and name the edition
in `note` ("per PTS"); `not_dukkha` is only for a word that is not dukkha at all. Do NOT translate the line. For each dukkha word in it, give the term in the
part of speech, number and case the Pali has, by the rules above: English (pain / painful / liable to pain / in pain /
experiencing pain / painfulness / uncomfortably / neither painful nor pleasant …) and Russian (боль / боль-дискомфорт /
дискомфорт / болезненный (in agreement) / испытывающий боль / болезненность / дискомфортно / ни болезненное ни
приятное …). If the word is not dukkha at all (dukkaṭa, dukkara, duka, dukkhetta, a place name), say so.
Do not use any tools. Reply with ONLY a JSON array, same order, one object per item: {"id", "words": the Pali dukkha
word(s), "grammar": short: form and part of speech, "en_term", "ru_term", "not_dukkha": true/false, "note": "" or short}.

"""
def run(model, items, path):
    if os.path.exists(path): return path, 'skip'
    prompt = open(f'{H}/rules/EN_SWAP.md').read() + '\n' + open(f'{H}/rules/PALI_CHECK.md').read() + TASK + json.dumps(items, ensure_ascii=False)
    p = subprocess.run(['agy', '-p', prompt, '--model', model, '--output-format', 'json'], cwd=f'{H}/run/empty', capture_output=True, text=True, timeout=1800)
    r = json.loads(p.stdout)
    if r.get('status') != 'SUCCESS': raise RuntimeError(str(r)[:300])
    t = r['response']; out = json.loads(t[t.index('['):t.rindex(']') + 1])
    if [o['id'] for o in out] != [i['id'] for i in items]: raise RuntimeError(f'{path}: ids differ')
    json.dump({'in': items, 'out': out, 'usage': r.get('usage')}, open(path, 'w'), ensure_ascii=False)
    return path, r.get('usage', {}).get('total_tokens')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--from', dest='start', type=int, default=0); a.add_argument('--count', type=int, default=300)
    a.add_argument('--size', type=int, default=50); a.add_argument('--model', default='gemini-4-neon-medium'); a.add_argument('--jobs', type=int, default=3); a.add_argument('--queue', default='terms_queue.json'); a.add_argument('--tag', default='t')
    x = a.parse_args()
    q = json.load(open(f'{H}/edited/{x.queue}'))[x.start:x.start + x.count]
    jobs = [(q[i:i + x.size], f'{H}/run/gem/{x.tag}_{x.start + i:04d}_{x.start + i + len(q[i:i + x.size]):04d}.out.json') for i in range(0, len(q), x.size)]
    print('Gemini left before:', usage())
    with cf.ThreadPoolExecutor(x.jobs) as ex:
        for f in cf.as_completed([ex.submit(run, x.model, it, p) for it, p in jobs]):
            try: print(*f.result())
            except Exception as e: print('ERROR', e)
    print('Gemini left after:', usage())
