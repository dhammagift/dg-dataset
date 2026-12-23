#!/usr/bin/env python3
"""Pilot of the human survey on models: each respondent is a fresh agy session in a fresh empty dir, sees ONE form.
    python3 run_agy.py --models gemini-4-neon-medium gemini-4-carbon-medium gemini-4-hydrogen-medium --n 5
Writes raw/<model>_<form>_<i>.json {model, form, i, conversation_id, response, time}."""
import argparse, concurrent.futures as cf, json, os, subprocess, tempfile, time
H = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get('RAW', 'raw'); FORMS = os.environ.get('FORMS', 'A B').split(); os.makedirs(f'{H}/{RAW}', exist_ok=True)
SCR = '/tmp/claude-0/-var-www-dg-dataset/69637071-842c-43cb-b3f9-9894083469af/scratchpad'
def one(model, form, i):
    out = f'{H}/{RAW}/{model}_{form}_{i}.json'
    if os.path.exists(out): return out, 'skip'
    d = tempfile.mkdtemp(prefix='resp_', dir=SCR)            # fresh empty dir: no project files, no rules
    p = subprocess.run(['/root/.local/bin/agy', '-p', open(f'{H}/{form}.md').read(), '--model', model, '--output-format', 'json'],
                       cwd=d, capture_output=True, text=True, timeout=600)
    r = json.loads(p.stdout)
    json.dump({'model': model, 'form': form, 'i': i, 'conversation_id': r.get('conversation_id'), 'status': r.get('status'),
               'response': r.get('response'), 'time': time.strftime('%F %T')}, open(out, 'w'), ensure_ascii=False, indent=1)
    return out, r.get('conversation_id')
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--models', nargs='+'); a.add_argument('--n', type=int, default=5); x = a.parse_args()
    jobs = [(m, f, i) for m in x.models for f in FORMS for i in range(1, x.n + 1)]
    with cf.ThreadPoolExecutor(4) as ex:
        for f in cf.as_completed([ex.submit(one, *j) for j in jobs]):
            try: print(*f.result())
            except Exception as e: print('ERROR', e)
