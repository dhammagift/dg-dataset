#!/usr/bin/env python3
"""Safe template pass for dukkha on the COPIES of Sujato / Brahmali (work/dukkha/edited/*+edited+o).
Originals are never touched (/root/sc-translation, dg.db are read-only here).
Only phrases whose Pali grammar is certain from the English alone; everything else is left for the agents.
Applies only where the Pali of the segment (plus the segments merged into it) has 'dukkh'.
    python3 edit_regex.py            # apply, write edited/changes.jsonl and edited/todo.jsonl
    python3 edit_regex.py --test     # self-check
"""
import json, os, re, sqlite3, sys, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
ED = os.path.join(HERE, '..', 'edited')
DB = '/var/www/dg-node-test/dg.db'
OF = r'(cessation|origin|origination|arising|end|ending|stilling|mass|truth|truths|noble truth|root|source|cause|making an end|end-maker|ender)'
# (name, pattern, replacement) in order; the first rules are the specific ones
# substantivized adjective, decided by the Pali (owner's table, doc 07, SN 35.19 / 35.20 / 14.35): dukkhaṁ so abhinandati
# is "takes pleasure in what's liable to pain" (RU «в болезненном»), not the noun "pain"
SUBST = re.compile(r'dukkha[ṁṃm] so abhinandati', re.I)
RULES_SUBST = [('subst-abhinandati', re.compile(r'\bpleasure in suffering\b'), 'pleasure in what’s liable to pain')]
# adukkhamasukha (owner 2026-12-10): "neutral" -> "neither painful nor pleasant", only where the Pali has it
ADM = re.compile(r'adukkhamasukh', re.I)
RULES_ADM = [('neutral', re.compile(r'\b([Nn])eutral\b'), lambda m: ('N' if m.group(1) == 'N' else 'n') + 'either painful nor pleasant')]
RULES = [
    # noun dukkha (the term): the formulas
    ('of-noun', re.compile(OF + r' of suffering\b'), r'\1 of pain'),
    ('this-is', re.compile(r'\b([Tt]his|[Tt]hat) is suffering\b'), r'\1 is pain'),       # idaṁ dukkhaṁ (the first truth)
    ('what-is-def', re.compile(r'\b([Ww]hat) is suffering\?'), r'\1 is pain?'),            # katamañca dukkhaṁ
    ('harm-and', re.compile(r'\bharm and suffering\b'), 'harm and pain'),                  # ahitāya dukkhāya
    ('detriment', re.compile(r'\bdetriment, and suffering\b'), 'detriment, and pain'),
    ('free-from', re.compile(r'\b(freed|free|released|liberated) from (all )?suffering\b'), r'\1 from \2pain'),
    ('from-all', re.compile(r'\bfrom all suffering\b'), 'from all pain'),
    ('all-the', re.compile(r'\ball the suffering\b'), 'all the pain'),
    ('end-v', re.compile(r'\b(can’t|can|cannot|to|will|they|you|would) end suffering\b'), r'\1 end pain'),
    ('in-noun', re.compile(r'\b(pleasure|delight|mired|swamped|fall|fallen|falls) (in|by|into) suffering\b'), r'\1 \2 pain'),
    ('about', re.compile(r'\babout suffering\b'), 'about pain'),
    ('that-suffering-is', re.compile(r'\bthat suffering is\b'), 'that pain is'),
    # adjective dukkha, predicate of a thing: "liable to pain"
    ('q-or', re.compile(r'\bis it suffering or\b'), 'is it liable to pain or'),
    ('imp-is', re.compile(r'\bimpermanent is suffering\b'), 'impermanent is liable to pain'),
    ('whats-is', re.compile(r'\b([Ww]hat’s|[Ww]hat is) suffering is\b'), r'\1 liable to pain is'),   # yaṁ dukkhaṁ tadanattā
    ('also', re.compile(r'\b(is|are) also suffering\b'), r'\1 also liable to pain'),
    ('imp-list', re.compile(r'\bimpermanent, suffering\b'), 'impermanent, liable to pain'),           # aniccaṁ dukkhaṁ anattā
    # dukkhita in the illness formula: "in pain", never "ill"/"suffering"
    ('sick', re.compile(r'\b(is|was|were|are) sick, suffering\b'), r'\1 sick, experiencing pain'),
]

def spans(order, en):
    """segment -> the segments its English covers (itself and the following ones with no English: merged)."""
    out, cur = {}, None
    for s in order:
        if (en.get(s) or '').strip(): cur = s; out[cur] = [s]
        elif cur: out[cur].append(s)
    return out

def apply(text, pali=''):
    hits = []
    for name, rx, rep in (RULES_SUBST if SUBST.search(pali) else []) + (RULES_ADM if ADM.search(pali) else []) + RULES:
        text, n = rx.subn(rep, text)
        if n: hits.append(name)
    return text, hits

def main():
    c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    root = dict(c.execute("select segment_id, txt from texts where kind='root'"))
    changes, todo, cnt = [], [], collections.Counter()
    for f in sorted(glob.glob(os.path.join(ED, '*+edited+o', '**', '*.json'), recursive=True)):
        d = json.load(open(f))
        sp = spans(list(d), d); changed = False
        for s, group in sp.items():
            if 'dukkh' not in ' '.join(root.get(g, '') for g in group).lower() or not re.search(r'suffer|neutral', d[s], re.I):
                continue
            new, hits = apply(d[s], ' '.join(root.get(g, '') for g in group))
            if hits:
                changes.append({'id': s, 'before': d[s], 'after': new, 'rules': hits}); d[s] = new; changed = True
                cnt.update(hits)
            if 'suffer' in new.lower():
                todo.append({'id': s, 'en': new, 'pali': ' | '.join(root.get(g, '') for g in group)})
        if changed:
            json.dump(d, open(f, 'w'), ensure_ascii=False, indent=2)
    for name, rows in (('changes', changes), ('todo', todo)):
        with open(os.path.join(ED, name + '.jsonl'), 'w') as fp:
            fp.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
    print('changed segments', len(changes), '| left with "suffer" for the agents', len(todo))
    for k, v in cnt.most_common(): print(' ', v, k)

def test():
    t = lambda s: apply(s)[0]
    assert t('This is the cessation of suffering.') == 'This is the cessation of pain.'
    assert t('‘This is suffering’') == '‘This is pain’'
    assert t('And what is suffering?') == 'And what is pain?'
    assert t('But if it’s impermanent, is it suffering or happiness?') == 'But if it’s impermanent, is it liable to pain or happiness?'
    assert t('What’s suffering is not-self.') == 'What’s liable to pain is not-self.'
    assert t('He was sick, suffering, gravely ill.') == 'He was sick, experiencing pain, gravely ill.'
    assert apply('If you take pleasure in the eye, you take pleasure in suffering.', 'yo cakkhuṁ abhinandati, dukkhaṁ so abhinandati')[0].endswith('in what’s liable to pain.')
    assert t('If you don’t take pleasure in suffering') == 'If you don’t take pleasure in pain'
    assert apply('a painful, or neutral feeling', 'adukkhamasukhaṁ')[0] == 'a painful, or neither painful nor pleasant feeling'
    assert t('a neutral feeling') == 'a neutral feeling'
    assert t('He is suffering greatly.') == 'He is suffering greatly.'          # left for the agents
    assert t('resulting in suffering and') == 'resulting in suffering and'       # bahuvrīhi: agents
    assert spans(['a', 'b', 'c'], {'a': 'x', 'b': '', 'c': 'y'}) == {'a': ['a', 'b'], 'c': ['c']}
    print('ok')

if __name__ == '__main__':
    test() if '--test' in sys.argv else main()
