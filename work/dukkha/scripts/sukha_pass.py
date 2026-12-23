#!/usr/bin/env python3
"""Sukha pass (owner 2026-12-14): in lines whose Pali has both sukha and dukkha, the translator's word for sukha
(happiness / happy / bliss) takes the register of the dukkha word: pain -> pleasure / pleasant, discomfort ->
comfort / comfortable. Words for somanassa ("happiness" in the jhana formula and the faculties) and piti stay.
Only these replacements; every change is logged to edited/changes.gem.jsonl."""
import json, glob, re, os, sqlite3, time
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = [  # (id regex, old, new): applied to every line in the both-list whose id matches and that contains old
 (r'.', 'liable to pain or happiness?', 'liable to pain or pleasant?'),
 (r'^thag14\.2:5\.1$', 'in happiness', 'in pleasure'),
 (r'^thag14\.2:6\.4$', 'nor happiness', 'nor pleasure'),
 (r'^thag17\.2:6\.1$', 'seen happiness as pain', 'seen pleasure as pain'),
 (r'^thag10\.3:5\.4$', 'finds happiness even among pains', 'finds pleasures even among pains'),
 (r'^snp3\.12:54\.[45]$', 'happiness', 'pleasure'),
 (r'^thig5\.3:3\.4$', 'finding no happiness', 'finding no comfort'),
 (r'^ud2\.8:[12]\.\d+$', 'so very blissful', 'so very pleasant'),
 (r'^ud2\.8:18\.3$', 'guise of happiness', 'guise of pleasure'),
 (r'^(dn30|dn26|mn135):', 'welfare and happiness', 'welfare and pleasure'),
 (r'^(dn1|mn102):', 'both happiness and pain', 'both pleasure and pain'),
 (r'.', 'want to be happy and recoil', 'want pleasure and recoil'),
 (r'.', 'wants to be happy and recoils', 'wants pleasure and recoils'),
 (r'.', 'wanting to be happy and recoiling', 'wanting pleasure and recoiling'),
 (r'^an9\.(34|41):', 'Suppose a happy person were', 'Suppose a person in comfort were'),
 (r'^(an10\.187|an10\.143):', 'that which has happiness as outcome', 'that which has a pleasant outcome'),
 (r'^(an10\.144|an10\.188):', 'that which results in happiness', 'that which has a pleasant result'),
 (r'^an2\.230-279:', 'have happiness as outcome', 'have a pleasant outcome'),
 (r'^an2\.230-279:', 'result in happiness', 'have a pleasant result'),
 (r'^an10\.6[56]:2\.1$', 'what is happiness and what is pain', 'what is pleasure and what is pain'),
 (r'^an10\.66:2\.2$', 'satisfaction is happiness', 'satisfaction is pleasant'),
 (r'^an10\.65:2\.2$', 'no rebirth is happiness', 'no rebirth is pleasant'),
 (r'^an4\.49:', 'liable to pain as happiness', 'liable to pain as pleasant'),
 (r'^mn66:', 'things that bring happiness', 'things that bring pleasure'),
 (r'^mn94:6\.8$', 'experiencing bliss', 'experiencing pleasure'),
 (r'^mn14:[45]\.\d+$', 'rapture and bliss', 'rapture and pleasure'),
 (r'^mn79:22\.(2|9|12)$', 'absolutely happy', 'experiencing absolute pleasure'),
 (r'^mn79:22\.15$', 'absolutely happy world', 'absolutely pleasant world'),
 (r'^(sn35\.14[14]|sn22\.19):', 'be happiness?', 'be pleasant?'),
 (r'^sn22\.3:[89]\.2$', 'happy when they’re happy', 'comfortable when they’re comfortable'),
 (r'^sn35\.241:4\.2$', 'happy when they’re happy and experiencing pain when they’re experiencing pain',
  'comfortable when they’re comfortable and uncomfortable when they’re uncomfortable'),  # same formula as SN 22.3 (owner 2026-12-12)
 (r'^sn24\.43:0\.3$', 'The Self is Happy and Experiencing Pain', 'The Self Experiences Pleasure and Pain'),
 (r'^sn24\.43:1\.1$', 'The self is happy and experiencing pain', 'The self experiences pleasure and pain'),
 (r'^pli-tv-pvr3:4\.2$', 'brings happiness', 'brings pleasure'),
 (r'^pli-tv-bu-vb-pj1:1\.5\.6$', 'abandoning of bliss and pain', 'abandoning of pleasure and pain'),
 (r'^pli-tv-bu-vb-pj1:1\.5\.6$', 'neither pain nor bliss', 'neither pain nor pleasure'),
]
both = set(json.load(open(f'{H}/run/sukha_both.json'))['both'])
log = open(f'{H}/edited/changes.gem.jsonl', 'a'); n = 0; used = [0] * len(G)
for f in glob.glob(f'{H}/edited/*+edited+o/**/*.json', recursive=True):
    d = json.load(open(f)); ch = False
    for k, v in d.items():
        if k not in both: continue
        new = v
        for i, (rx, a, b) in enumerate(G):
            if re.search(rx, k) and a in new: new = new.replace(a, b); used[i] += 1
        if new != v:
            log.write(json.dumps({'id': k, 'before': v, 'after': new, 'by': 'sukha pass (owner 2026-12-14): sukha takes the register of dukkha'}, ensure_ascii=False) + '\n')
            d[k] = new; ch = True; n += 1
    if ch: json.dump(d, open(f, 'w'), ensure_ascii=False, indent=2)
print('lines changed', n); print('unused rules', [G[i][1] for i, u in enumerate(used) if not u])
