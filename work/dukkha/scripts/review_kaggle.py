#!/usr/bin/env python3
"""English-naturalness review of the dukkha swaps through the local Kaggle Model Proxy bridge (127.0.0.1:8099, free).
    python3 scripts/review_kaggle.py [--model openai/gpt-oss-120b] [--from 0] [--count 100] [--jobs 8]
Writes run/kg/<model>_<from>_<to>.jsonl (every line with its verdict); the flags are re-checked by hand."""
import argparse, concurrent.futures as cf, json, os, re, sys, time, urllib.request
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{H}/kaggle'); RULES = open(f'{H}/kaggle/review.py').read().split('RULES = """')[1].split('"""')[0]
KEY = dict(l.strip().split('=', 1) for l in open('/root/.secrets/kaggle-proxy.env') if '=' in l)['KAGGLE_PROXY_LOCAL_KEY']
def chat(model, r):
    msgs = [{'role': 'system', 'content': RULES}, {'role': 'user', 'content': f"Pali: {r['pali']}\nOriginal: {r['before']}\nEdited: {r['after']}"}]
    b = json.dumps({'model': model, 'messages': msgs, 'max_tokens': 1500, 'temperature': 0}).encode()
    for i in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:8099/v1/chat/completions', b,
                {'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'}), timeout=300))
            t = d['choices'][0]['message']['content'] or ''
            return json.loads(t[t.index('{'):t.rindex('}') + 1])
        except Exception as e: err = str(e); time.sleep(5 * (i + 1))
    return {'flag': None, 'error': err[:200]}
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--model', default='openai/gpt-oss-120b'); a.add_argument('--from', dest='start', type=int, default=0)
    a.add_argument('--count', type=int, default=100); a.add_argument('--jobs', type=int, default=8); a.add_argument('--src', default='lines.jsonl'); x = a.parse_args()
    rows = [json.loads(l) for l in open(f'{H}/kaggle/' + x.src)][x.start:x.start + x.count]
    os.makedirs(f'{H}/run/kg', exist_ok=True)
    out = f"{H}/run/kg/{x.model.split('/')[-1]}_{x.start:04d}_{x.start + len(rows):04d}.jsonl"
    with cf.ThreadPoolExecutor(x.jobs) as ex, open(out, 'w') as fo:
        res = list(ex.map(lambda r: {**r, **chat(x.model, r)}, rows))
        for r in res: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(out, 'lines', len(res), 'flagged', sum(1 for r in res if r.get('flag')), 'errors', sum(1 for r in res if r.get('flag') is None))
