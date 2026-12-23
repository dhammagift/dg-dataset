#!/usr/bin/env python3
"""Send consistency clusters (same Pali dukkha form + next word, different English renderings) to a model via agy.
check_swap/consistency.json -> check_swap/out_cons_NN.json. The model only reports."""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__)); import check_swap as cs
H = cs.H
TASK = """
# Task: CONSISTENCY of renderings
Each item is one Pali dukkha form (with the next Pali word) and the different English renderings it got across the corpus
(the dukkha-related English words found in each line, with a count, sample ids and one example line).
Different renderings are fine when the Pali grammar or context differs (rules above). Report ONLY real inconsistencies:
the same Pali form in the same kind of context rendered differently, where one rendering is wrong by the rules
(or a non-dukkha word like "badly", "hurt", "sorrow", "suffering" left where other places substitute).
"(none)" means the line has no such English word (term-only or merged line): ignore unless the others show it should have one.
Do not use any tools. Reply with ONLY a JSON array (empty [] if none), each
{"pali": ..., "wrong_ids": [...], "now": "...", "fix": "...", "why": "short reason"}.
"""
def run(n, xs, model):
    path = f'{H}/check_swap/out_cons_{n:02d}.json'
    if os.path.exists(path): return n, 'skip'
    prompt = open(f'{H}/rules/EN_SWAP.md').read() + TASK + json.dumps(xs, ensure_ascii=False)
    for _ in range(2):
        try:
            out = cs.ask(model, prompt)
            json.dump({'model': model, 'via': 'agy', 'out': out}, open(path, 'w'), ensure_ascii=False, indent=1)
            return n, len(out)
        except Exception as e: err = e
    return n, f'FAILED: {err}'
if __name__ == '__main__':
    model = sys.argv[1] if len(sys.argv) > 1 else 'gemini-4-neon-high'
    cl = json.load(open(f'{H}/check_swap/consistency.json'))['clusters']
    parts = [cl[i:i + 40] for i in range(0, len(cl), 40)]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(lambda a: run(a[0] + 1, a[1], model), enumerate(parts)): print(*r, flush=True)
