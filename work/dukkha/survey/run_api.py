#!/usr/bin/env python3
"""Same pilot over OpenAI-compatible APIs: each respondent = one stateless request (no history), ONE form.
    python3 run_api.py  -> raw/<provider>__<model>_<form>_<i>.json  (keys read from the secrets file, never printed)"""
import concurrent.futures as cf, json, os, time, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('RAW', 'raw'); FORMS = os.environ.get('FORMS', 'A B').split(); os.makedirs(f'{H}/{RAW}', exist_ok=True)
K = dict(l.strip().split('=', 1) for l in open('/root/.secrets/huggingface.env') if '=' in l and not l.startswith('#'))
P = {'deepseek': ('https://api.deepseek.com/chat/completions', 'DEEPSEEK_TOKEN', 'deepseek-flash'),
     'mistral': ('https://api.mistral.ai/v1/chat/completions', 'MISTRAL_TOKEN', 'mistral-medium-latest'),
     'groq': ('https://api.groq.com/openai/v1/chat/completions', 'GROQ_TOKEN', 'openai/gpt-oss-120b'),
     'nvidia': ('https://integrate.api.nvidia.com/v1/chat/completions', 'NVDA_TOKEN', 'nvidia/nemotron-3-ultra-550b-a55b'),
     'zai': ('https://api.z.ai/api/paas/v4/chat/completions', 'ZAI_TOKEN', 'glm-5.3-flash'),
     'openrouter-grok': ('https://openrouter.ai/api/v1/chat/completions', 'OROUTER_TOKEN', 'x-ai/grok-4.6'),
     'openrouter-gpt': ('https://openrouter.ai/api/v1/chat/completions', 'OROUTER_TOKEN', 'openai/gpt-5.6-luna')}
def one(prov, form, i):
    url, key, model = P[prov]; out = f"{H}/{RAW}/{prov}__{model.replace('/', '_')}_{form}_{i}.json"
    if os.path.exists(out): return out, 'skip'
    body = json.dumps({'model': model, 'messages': [{'role': 'user', 'content': open(f'{H}/{form}.md').read()}], 'temperature': 0.7, 'max_tokens': 4000}).encode()
    req = urllib.request.Request(url, body, {'Authorization': 'Bearer ' + K[key].strip().strip('"'), 'Content-Type': 'application/json', 'User-Agent': 'survey-pilot'})
    d = json.load(urllib.request.urlopen(req, timeout=300))
    json.dump({'model': f'{prov}:{model}', 'form': form, 'i': i, 'conversation_id': d.get('id'), 'response': d['choices'][0]['message']['content'],
               'usage': d.get('usage'), 'time': time.strftime('%F %T')}, open(out, 'w'), ensure_ascii=False, indent=1)
    return out, d.get('id')
if __name__ == '__main__':
    jobs = [(p, f, i) for p in os.environ.get('PROVS', ' '.join(P)).split() for f in FORMS for i in range(1, 6)]
    with cf.ThreadPoolExecutor(6) as ex:
        for f in cf.as_completed([ex.submit(one, *j) for j in jobs]):
            try: print(*f.result())
            except Exception as e: print('ERROR', str(e)[:150])
