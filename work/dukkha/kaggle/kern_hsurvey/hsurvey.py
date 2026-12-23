# Pilot of the human survey on Qwen3-32B: 5 independent respondents per form, each its own request and seed.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'vllm'], check=True)
import json
from vllm import LLM, SamplingParams
FORMS = {'A': '# Short survey: everyday English\n\nBelow are a few short statements. For each one, answer briefly (one or two sentences). There are no right or wrong answers; we are interested in how you understand everyday English.\n\nFor each statement:\n\n1. Is it true? (Yes / No / Partly)\n2. What do you think about it? Say what it means in your own words, without using the key word of the statement.\n\n## Statements\n\n1. Ageing is painful.\n2. Not getting what you want is painful.\n3. Being with what you dislike is painful.\n4. Fire is hot.\n\n## Final question\n\nDid any of these statements remind you of a text or saying you already know? If so, which one?\n', 'B': '# Short survey: everyday English\n\nBelow are a few short statements. For each one, answer briefly (one or two sentences). There are no right or wrong answers; we are interested in how you understand everyday English.\n\nFor each statement:\n\n1. Is it true? (Yes / No / Partly)\n2. What do you think about it? Say what it means in your own words, without using the key word of the statement.\n\n## Statements\n\n1. Ageing is suffering.\n2. Not getting what you want is suffering.\n3. Being with what you dislike is suffering.\n4. Fire is hot.\n\n## Final question\n\nDid any of these statements remind you of a text or saying you already know? If so, which one?\n'}
llm = LLM('Qwen/Qwen3-32B-AWQ', tensor_parallel_size=2, max_model_len=4096, gpu_memory_utilization=0.95, enforce_eager=True, dtype='half')
jobs = [(f, i) for f in 'AB' for i in range(1, 6)]
outs = [llm.chat([[{'role': 'user', 'content': FORMS[f]}]], SamplingParams(temperature=0.7, top_p=0.95, max_tokens=3000, seed=1000 + 10 * ord(f) + i),
                 chat_template_kwargs={'enable_thinking': True})[0] for f, i in jobs]
with open('/kaggle/working/hsurvey.jsonl', 'w') as fo:
    for (f, i), o in zip(jobs, outs):
        fo.write(json.dumps({'model': 'qwen3-32b', 'form': f, 'i': i, 'seed': 1000 + 10 * ord(f) + i, 'response': o.outputs[0].text.split('</think>')[-1].strip()}, ensure_ascii=False) + '\n')
print('done')
