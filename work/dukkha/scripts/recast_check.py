#!/usr/bin/env python3
"""Independent recast detector (not audit_diff, whose whitelist grows with every approved change).
A changed hunk is regular only if the removed words are renderings of dukkha / sukha (or article / copula) and the
added words are the set forms (pain, painful, liable to, experiencing, too ...). Anything else -> recast candidate.
    python3 scripts/recast_check.py   -> lines with such hunks that are NOT labelled recast"""
import json, re, sys, os, difflib, collections
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{H}/scripts'); import audit_diff
FN = r"a|an|the|is|are|was|were|be|been|it|its|that|and|or"
REM = re.compile(rf"^(suffer\w*|pain\w*|miser\w*|unhapp\w*|sad|stress\w*|happ\w*|bliss\w*|unpleasant\w*|neutral|hurt\w*|ill|{FN})$", re.I)
ADD = re.compile(rf"^(pain|pains|painful\w*|painfully|discomfort|uncomfortabl\w*|liable|to|subject|experienc\w*|neither|nor|pleasant\w*|pleasure\w*|comfort\w*|too|what’s|neither-painful-nor-pleasant|{FN})$", re.I)
def strip(w): return re.sub(r"[’']s$", '', re.sub(r"^\W+|\W+$", '', re.sub(r"<[^>]*>", '', w)))
def hunks(o, n):
    ow = [x for w in o.split() for x in re.sub(r'[—–]', ' ', w).split()]; nw = [x for w in n.split() for x in re.sub(r'[—–]', ' ', w).split()]
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ow, nw, autojunk=False).get_opcodes():
        if op == 'equal': continue
        rem = [strip(w) for w in ow[i1:i2] if strip(w)]; add = [strip(w) for w in nw[j1:j2] if strip(w)]
        if [w for w in rem if not REM.match(w)] or [w for w in add if not ADD.match(w)]: yield ' '.join(ow[i1:i2]), ' '.join(nw[j1:j2])
if __name__ == '__main__':
    cur = audit_diff.load(f'{H}/edited/sujato+edited+o/**/*.json'); cur.update(audit_diff.load(f'{H}/edited/brahmali+edited+o/**/*.json'))
    orig = audit_diff.originals()
    A = {json.loads(l)['id']: json.loads(l) for l in open(f'{H}/edited/annotations.jsonl')}
    out = [(k, list(hunks(orig[k], v))) for k, v in cur.items() if orig.get(k) and orig[k] != v]
    out = [(k, h) for k, h in out if h]
    miss = [(k, h) for k, h in out if 'recast' not in A.get(k, {}).get('change_type', [])]
    over = [k for k, a in A.items() if 'recast' in a['change_type'] and k not in dict(out)]
    print('candidates', len(out), 'not labelled', len(miss), 'labelled but regular by this check', len(over))
    pat = collections.defaultdict(list)
    for k, h in miss: pat[' | '.join(f'{a} → {b}' for a, b in h)].append(k)
    for p, ks in sorted(pat.items(), key=lambda x: -len(x[1])): print(len(ks), ks[:4], '::', p[:200])
    print('OVER', over)
