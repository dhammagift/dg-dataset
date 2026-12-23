# Kaggle (2x T4): how does a native English reader take "X is liable to pain / painful / fraught with pain / subject to
# pain / brings pain"? Qwen3-32B with reasoning, 3 samples per sentence; output /kaggle/working/survey.jsonl.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'vllm'], check=True)
import json, itertools
from vllm import LLM, SamplingParams
SUBJECTS = ['Birth', 'Old age', 'Illness', 'Death', 'The eye', 'The body', 'The mind', 'Sights', 'Sounds', 'Feeling',
            'Consciousness', 'Form', "What's impermanent", 'Sensual pleasures', 'Separation from the loved', 'Poverty',
            'A new hut', 'Human life', 'Not getting what you wish for', 'The five grasping aggregates']
PHRASES = ['is liable to pain', 'is painful', 'is fraught with pain', 'is subject to pain', 'brings pain']
Q = """You are a careful native speaker of English and an editor. Read the sentence as an ordinary English reader would,
with no Buddhist background: "{s}."
Answer with ONLY one JSON object:
{{"reading": "A" | "B" | "C" | "D",   // A: the subject itself feels or undergoes pain; B: the subject causes or brings pain
                                     //   (a source of pain, now or later); C: it hurts right now / at that moment;
                                     //   D: other or unclear
  "potential": true | false,           // does it say pain CAN come (a liability), rather than that it is there?
  "natural": 1-5,                      // 5 = perfectly natural English, 1 = wrong or very odd
  "comment": "very short"}}"""
def fix(subj, ph):
    v = ph.replace('is ', 'are ') if subj in ('Sights', 'Sounds', 'Sensual pleasures', 'The five grasping aggregates') else ph
    return f'{subj} {v}' if v != 'brings pain' or subj not in ('Sights', 'Sounds', 'Sensual pleasures', 'The five grasping aggregates') else f'{subj} bring pain'
items = [(s, p, fix(s, p)) for s, p in itertools.product(SUBJECTS, PHRASES)]
llm = LLM('Qwen/Qwen3-32B-AWQ', tensor_parallel_size=2, max_model_len=4096, gpu_memory_utilization=0.95, enforce_eager=True, dtype='half')
msgs = [[{'role': 'user', 'content': Q.format(s=t)}] for _, _, t in items for _ in range(3)]
outs = llm.chat(msgs, SamplingParams(temperature=0.6, top_p=0.95, max_tokens=2500), chat_template_kwargs={'enable_thinking': True})
with open('/kaggle/working/survey.jsonl', 'w') as fo:
    for i, o in enumerate(outs):
        s, p, t = items[i // 3]; txt = o.outputs[0].text.split('</think>')[-1]
        try: v = json.loads(txt[txt.index('{'):txt.rindex('}') + 1])
        except Exception: v = {'reading': '?', 'comment': txt[:200]}
        fo.write(json.dumps({'subject': s, 'phrase': p, 'sentence': t, **v}, ensure_ascii=False) + '\n')
print('done', len(outs))
