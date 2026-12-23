# Kaggle notebook (2x T4, internet on): English-naturalness review of the dukkha swaps with an open model via vLLM.
# Input: lines.jsonl (id, pali, before, after) attached as a dataset; output: /kaggle/working/flags.jsonl.
# ponytail: one pass, flags only; a strong model (Claude) re-checks the flags, not every line.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'vllm'], check=True)
import glob, json
from vllm import LLM, SamplingParams

MODEL = 'Qwen/Qwen3-32B-AWQ'
THINK = True  # Qwen3 reasoning: slower, more attentive
SRC_NAME = 'terms.jsonl'
SRC = glob.glob(f'/kaggle/input/**/{SRC_NAME}', recursive=True)[0]
RULES = """You check term labels in a Pali dataset. For each line the Pali word dukkha (or a compound with it) was
labelled with an English and a Russian term, by these rules: noun -> "pain" / «боль» (or "discomfort" / «дискомфорт»
for the clearly mild, «боль-дискомфорт» for results of deeds); adjective agreeing in gender with a noun (dukkho m.,
dukkhā f., dukkhaṁ n. with a neuter noun) said of a thing -> "liable to pain" / «болезненный» (agreeing), of an
experience -> "painful"; dukkhī / dukkhita -> "experiencing pain"; adverb dukkhaṁ viharati / seti -> "uncomfortably";
adukkhamasukha -> "neither painful nor pleasant"; dukkhavipāka -> "with a painful result"; dukkhatā -> "painfulness".
The word may be only in another edition (`other_editions`): then the label follows that edition.
Flag ONLY a clear error: wrong part of speech (noun labelled as adjective or the reverse), wrong case/number/gender in
the Russian form, a label for a word that is not dukkha, or a Russian term that does not match the English one.
Do not flag style. Answer with ONLY one JSON object: {"flag": false} or {"flag": true, "why": "short", "fix": "short"}."""

def prompt(r):
    return [{'role': 'system', 'content': RULES},
            {'role': 'user', 'content': json.dumps({k: r.get(k, '') for k in ('pali', 'other_editions', 'words', 'grammar', 'en_term', 'ru_term')}, ensure_ascii=False)}]

rows = [json.loads(l) for l in open(SRC)]
llm = LLM(MODEL, tensor_parallel_size=2, max_model_len=4096, gpu_memory_utilization=0.95, enforce_eager=True, dtype='half')
outs = llm.chat([prompt(r) for r in rows], SamplingParams(temperature=0.6 if THINK else 0, top_p=0.95, max_tokens=3000 if THINK else 200), chat_template_kwargs={'enable_thinking': THINK})
n = 0
with open('/kaggle/working/flags.jsonl', 'w') as fo:
    for r, o in zip(rows, outs):
        t = o.outputs[0].text.split('</think>')[-1]
        try: v = json.loads(t[t.index('{'):t.rindex('}') + 1])
        except Exception: v = {'flag': True, 'kind': 'parse', 'why': t[:200]}
        n += bool(v.get('flag')); fo.write(json.dumps({**r, **v}, ensure_ascii=False) + '\n')
print('lines', len(rows), 'flagged', n)
