#!/usr/bin/env python3
"""Audit: every word changed in the edited copies vs the originals must be a dukkha rendering or a word of the
replacement family; anything else (tense, an added word, a recast) is listed for review. No model calls."""
import json, glob, difflib, re, collections, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(pat):
    d = {}
    for f in glob.glob(pat, recursive=True): d.update(json.load(open(f)))
    return d
REM = re.compile(r"^(suffer\w*|pain\w*|miser\w*|unhapp\w*|sad\w*|stress\w*|hard|misery|neutral|in|the|a|an|is|are|and|of|its|their|to|as|full|results?|resulting|future|there’s|living|truly|true|so|my|badly|feeling|tearful|was|be|that|have|has|happ\w*|bliss\w*|absolutely|wants?|wanting|person|self|experiencing|unpleasant|entail\w*|produce|things|discomfort|for|want|much)$", re.I)  # sukha pass: happy family out
ADD = re.compile(r"^(pain\w*|liable|to|discomfort|uncomfortabl\w*|experienc\w*|what’s|what|that|is|are|has|have|a|with|results?|outcome|leading|neither|nor|pleasant|much|and|in|the|future|one|lives?|they|their|truly|being|me|be|little|for|long|time|sad|tearful|was|so|it|its|of|pleasur\w*|pleasant|comfort\w*|absolute|experiences?|person|self|someone|subject|unpleasantness|neither-painful-nor-pleasant|subject|things|outcome|not|at|ease|too|for|want)$", re.I)  # sukha pass: pleasure / comfort in
KNOWN = {'an6.45:7.1', 'dhp331:4', 'sn23.40:1.1', 'sn23.16:0.3', 'snp1.3:27.2', 'dn33:1.10.55', 'an7.47:5.1', 'an7.47:5.7', 'an7.47:6.4', 'an7.47:7.3', 'an7.47:7.4'} | set(['dn8:3.4', 'dn8:3.5', 'dn16:5.21.1', 'dn16:5.21.3', 'dn16:6.12.10', 'dn19:32.5', 'dn31:21.2', 'dn31:23.1', 'dn31:23.3', 'sn3.14:4.3', 'sn3.14:5.2', 'sn9.7:2.4', 'snp4.16:16.2', 'snp5.1:9.4', 'snp5.1:11.1', 'an3.35:4.2', 'an3.35:5.1', 'an3.35:6.3', 'an3.35:7.1', 'an3.99:1.1', 'an3.99:2.5', 'an3.99:2.6', 'an3.137:1.2', 'an4.70:4.5', 'an7.64:2.2', 'an7.64:9.2', 'dhp83:3', 'ud4.4:5.5', 'ud4.4:6.6', 'thag18.1:23.4', 'thig16.1:4.4', 'thig16.1:14.1', 'thig16.1:37.4', 'cp9:54.4', 'cp9:58.2', 'cp31:9.3', 'pli-tv-bu-vb-pc65:1.9', 'pli-tv-bu-vb-pc65:1.12', 'pli-tv-bu-vb-pc65:1.15', 'pli-tv-kd5:6.2.1', 'pli-tv-kd6:12.3.1', 'pli-tv-kd15:14.2.2', 'pli-tv-kd15:16.2.20', 'pli-tv-kd15:27.2.2', 'pli-tv-kd15:27.2.6', 'pli-tv-kd15:27.5.17', 'pli-tv-kd15:37.1.128', 'pli-tv-pvr7:25.20', 'pli-tv-pvr7:25.21', 'ud2.6:6.2', 'pli-tv-kd15:11.5.2', 'dhp201:2', 'mn37:3.5', 'snp3.10:18.4', 'dn28:15.4', 'mn13:33-35.3', 'mn44:25.1', 'mn53:18.5', 'ja18:1.2'])  # owner 2026-12-22: translator's other word for dukkha (badly, hurt, joys and sorrows ...) swapped  # owner 2026-12-21: -pi restored as 'too' on every item of the list
def originals():
    # Sujato from disk, Brahmali from the DB (the edit logs' first 'before' can already be an edited text)
    import sqlite3
    d = load('/root/sc-translation/en/sujato/**/*.json')
    c = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
    d.update({s: t for s, t in c.execute("select segment_id, txt from texts where translator='brahmali' and kind='translation'")})
    return d
def strip(w):
    w = re.sub(r"<[^>]*>", '', w)
    w = re.sub(r"^\W+|\W+$", '', w)          # punctuation and quotes around the word
    return re.sub(r"[’']s$", '', w)            # possessive: suffering’s -> suffering
def audit():
    cur = load(f'{H}/edited/sujato+edited+o/**/*.json'); orig = originals()
    cur.update(load(f'{H}/edited/brahmali+edited+o/**/*.json'))
    out = []
    for k, v in cur.items():
        o = orig.get(k)
        if o is None or o == v or k in KNOWN: continue
        ow = [x for w in o.split() for x in re.sub(r'[—–]', ' ', w).split()]; nw = [x for w in v.split() for x in re.sub(r'[—–]', ' ', w).split()]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ow, nw, autojunk=False).get_opcodes():
            if op == 'equal': continue
            rem = [strip(w) for w in ow[i1:i2]]; add = [strip(w) for w in nw[j1:j2]]
            if [w for w in rem if w and not REM.match(w)] + [w for w in add if w and not ADD.match(w)]:
                out.append((k, ' '.join(ow[max(0, i1 - 3):i2 + 3]), ' '.join(nw[max(0, j1 - 3):j2 + 3])))
    return out
if __name__ == '__main__':
    r = audit(); print(len(r))
    for k, a, b in r: print(k, '|', a, '=>', b)
