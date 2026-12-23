#!/usr/bin/env python3
"""Check the dukkha / sukha substitutions in sujato+edited+o / brahmali+edited+o with Claude via agy.
The model only reports problems; nothing is edited. Input check_swap/all.json (id, tr, pali, before, after).

    python3 scripts/check_swap.py [--model claude-sonnet-5-5-medium] [--size 120] [--only 1,2] [--jobs 2]
    -> check_swap/out_NN.json (resumable)"""
import argparse, concurrent.futures as cf, json, os, re, subprocess

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASK = """
# Task: CHECK (not do) the substitution
Each item: `pali` (the line), `before` (the translator's English), `after` (our edited English, where only the
dukkha word(s), and sukha in the same line, were replaced by the rules above). Check every `after` against the Pali
and the rules. Report ONLY real problems:
- wrong_form: the dukkha/sukha word has the wrong form for the Pali (part of speech, number, predicate of a thing
  vs experience, catechism, compound, dukkhī/dukkhita, adverb);
- missed: a dukkha/sukha of the Pali still rendered "suffering", "stress", "unsatisfactory", "ill", "happiness",
  "happy", "bliss" etc. in `after`;
- not_dukkha: a word changed where the Pali has no dukkh-/sukh- for it (e.g. it renders domanassa, somanassa, pīti, dukkara, dukkata);
- extra_change: `after` changed a word that does not render dukkha/sukha (tense, an added or dropped word);
- grammar: `after` is ungrammatical English around the changed word (article, number, verb agreement).
Do NOT report: style preferences, the choice pain vs discomfort when the context allows either, "liable to pain"
where "painful" might also fit (when in doubt the rules choose "liable to pain"), anything not about the changed
words. No recasts: a fix changes only the dukkha/sukha word(s) and what grammar strictly needs.
Do not use any tools. Reply with ONLY a JSON array of problems (empty [] if none), each
{"id": ..., "kind": ..., "now": "the wrong words in after", "fix": "the corrected words", "why": "short reason"}.

"""


TASK_UNCHANGED = """
# Task: CHECK lines we left UNCHANGED
Each item: `pali` (the line, it has dukkh-/dukh-) and `after` (the translator's English, left as it is). We decided no
change was needed. Report ONLY lines where that is wrong by the rules above:
- missed: dukkha (or sukha in the same line) still rendered "suffering", "stress", "unsatisfactory", "ill", "hard",
  "misery", "happiness" etc.;
- wrong_form: the translator's word is "pain"/"painful" but the Pali needs another form (e.g. a predicate of a thing
  "liable to pain", substantivized "what's liable to pain", catechism "painful", dukkhadhamma "subject to pain",
  dukkhī/dukkhita, adverb "uncomfortably", number);
Do NOT report lines where dukkh- is part of another word (dukkara, dukkaṭa, dukkhama…), or where the English is already right.
Do not use any tools. Reply with ONLY a JSON array of problems (empty [] if none), each
{"id": ..., "kind": ..., "now": "the words in after", "fix": "the corrected words", "why": "short reason"}.

"""


TASK_TERMS = """
# Task: CHECK term labels (term_only lines)
These lines have no English word for dukkha in the translation, so the line stays as it is and gets a label `en_term`:
the English term in the form the Pali requires (by the rules above), one per dukkha word in `words`, comma-separated,
in the Pali order. Check each label against the Pali. Report ONLY real errors: wrong form for the Pali (part of
speech, number, predicate of a thing "liable to pain" vs experience "painful", catechism "painful", dukkhadhamma
"subject to pain", dukkhī/dukkhita "experiencing pain"/"uncomfortable", adverb "uncomfortably", compounds,
adukkhamasukha "neither painful nor pleasant"), a missing or extra term, or not dukkha at all (dukkara, dukkaṭa...).
Owner decisions that are NOT errors: bahudukkha "liable to much pain and discomfort"; catechism "painful";
ahitāya dukkhāya "pain"; first-truth lists "painful" with pi as "too". Do not report style.
`translation`, `prev`, `next` are the translator's text of this line and its neighbours (where they merged or abbreviated).
If the dukkha word IS rendered in `translation` itself, report kind "translated" (the line should be substituted, not term-only).
Do not use any tools. Reply with ONLY a JSON array of problems (empty [] if none), each
{"id": ..., "kind": ..., "now": en_term, "fix": "the corrected label", "why": "short reason"}.

"""


def ask(model, prompt):
    p = subprocess.run(['agy', '-p', prompt, '--model', model, '--output-format', 'json'], cwd=f'{H}/run/empty',
                       capture_output=True, text=True, timeout=1800)
    r = json.loads(p.stdout)
    if r.get('status') != 'SUCCESS':
        raise RuntimeError(str(r)[:300])
    t = re.sub(r'^```(?:json)?\s*|\s*```$', '', r['response'].strip())
    return json.loads(t[t.index('['):t.rindex(']') + 1])


def run(model, n, xs, path):
    prompt = open(f'{H}/rules/EN_SWAP.md').read() + (TASK_UNCHANGED if args.input.startswith('unch') else TASK_TERMS if args.input.startswith('terms') else TASK) + json.dumps(
        [{k: v for k, v in x.items() if k not in ('tr', 'dups')} for x in xs], ensure_ascii=False)
    err = None
    for _ in range(2):
        try:
            out = ask(model, prompt)
            ids = {x['id'] for x in xs}
            out = [y for y in out if y.get('id') in ids]
            json.dump({'model': model, 'via': 'agy', 'ids': [x['id'] for x in xs], 'out': out},
                      open(path, 'w'), ensure_ascii=False, indent=1)
            return n, len(out)
        except Exception as e:
            err = e
    return n, f'FAILED: {err}'


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--model', default='claude-sonnet-5-5-medium')
    a.add_argument('--size', type=int, default=120); a.add_argument('--only', default='')
    a.add_argument('--jobs', type=int, default=2); a.add_argument('--input', default='uniq'); args = a.parse_args()
    rows = json.load(open(f'{H}/check_swap/{args.input}.json')); os.makedirs(f'{H}/run/empty', exist_ok=True)
    only = {int(s) for s in args.only.split(',') if s}
    jobs = []
    for i in range(0, len(rows), args.size):
        n = i // args.size + 1; path = f'{H}/check_swap/out_{args.input}_{n:02d}.json'
        if (not only or n in only) and not os.path.exists(path):
            jobs.append((n, rows[i:i + args.size], path))
    print(len(jobs), 'batches of', (len(rows) + args.size - 1) // args.size, flush=True)
    with cf.ThreadPoolExecutor(args.jobs) as ex:
        for n, res in ex.map(lambda j: run(args.model, *j), jobs):
            print(n, res, flush=True)
