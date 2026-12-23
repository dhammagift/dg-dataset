# Kaggle notebook (2x T4, internet on): English-naturalness review of the dukkha swaps with an open model via vLLM.
# Input: lines.jsonl (id, pali, before, after) attached as a dataset; output: /kaggle/working/flags.jsonl.
# ponytail: one pass, flags only; a strong model (Claude) re-checks the flags, not every line.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'vllm'], check=True)
import glob, json
from vllm import LLM, SamplingParams

MODEL = 'Qwen/Qwen3-32B-AWQ'
THINK = True  # Qwen3 reasoning: slower, more attentive
SRC_NAME = 'lines.jsonl'  # lines.jsonl for the full run
SRC = glob.glob(f'/kaggle/input/**/{SRC_NAME}', recursive=True)[0]
RULES = """You review an edited English Buddhist translation. In each line only the word(s) for the Pali "dukkha" were
replaced: "suffering" became "pain" (bodily, strong), "discomfort" / "uncomfortably" (mild, everyday), "liable to pain"
(an adjective said of a thing: the eye, the body, old age; it means it can hurt, not that it hurts now), "painful"
(an experience that hurts while lived), "experiencing pain", "painful result", "painfulness", "neither painful nor
pleasant". These choices are intended; do not argue with them: "Liable to pain, sir." as an answer, "what's liable
to pain" for a substantivized adjective, "pain" (not "suffering") in the four truths and "cessation of pain" are all
correct. "happiness" left next to "pain" is a known later step: do not flag it. "neither painful nor pleasant" IS the
dukkha word (adukkhamasukha, Sujato's "neutral"): replacing "neutral" is intended, do not flag it as a changed word;
but do flag it when it makes clumsy English (e.g. "a neither painful nor pleasant feeling"). The Pali is given only for reference.
Flag a line ONLY if: (a) the edited English is ungrammatical or clearly unnatural; (b) the meaning of the sentence
changed or became wrong or self-contradictory (e.g. reads as "it hurts right now" where the sentence states a general
property, or the opposite of the original); (c) a word other than the dukkha word changed (tense, an added or lost word).
Answer with ONLY one JSON object: {"flag": false} or {"flag": true, "kind": "a|b|c", "why": "short", "fix": "short"}."""

def prompt(r):
    return [{'role': 'system', 'content': RULES},
            {'role': 'user', 'content': f"Pali: {r['pali']}\nOriginal: {r['before']}\nEdited: {r['after']}"}]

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
