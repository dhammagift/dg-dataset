#!/usr/bin/env python3
"""Invariants of the English dukkha dataset; no model calls. Run after every edit:
    python3 scripts/invariants.py          -> prints each check, exit 1 if any fails
1 the edited copies hold the same segments as the originals
2 every changed line has dukkha in its Pali line, within 3 lines (verse order), or in a …pe… formula nearby
3 a changed hunk outside the regular forms is labelled recast (scripts/recast_check.py)
4 every changed line has an annotation, and every annotation is a changed line
5 no 'suffering' family left in a line counted as substituted / unchanged
6 the test DB holds exactly the edited text
7 the review sheet counts add up (passed + open + failed = substituted + unchanged; result term only / not dukkha, none empty)"""
import collections, csv, json, os, re, sqlite3, subprocess, sys, tempfile
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{H}/scripts')
import audit_diff, recast_check
DK = re.compile(r'du(k)?kh', re.I)
# 'suffering' as a rendering; not the verb 'suffer painful feelings' (vedeti) nor 'stress' (upāyāsa)
BAD = re.compile(r'\bsuffering\b(?!\s+(painful|from))|\bsufferings\b|unsatisf\w*', re.I)
BAD_OK = {'an10.95:7.1': "'to end the cycle of suffering' renders ñāyassa adhigamāya: no dukkha behind it, left"}
# headings (not in the test DB): the Pali title has dukkha
NAMES = {'iti-name:34.iti28': 'Dukkhavihārasutta', 'mn-name:16.mn13': 'Mahādukkhakkhandhasutta',
         'mn-name:17.mn14': 'Cūḷadukkhakkhandhasutta', 'sn-name:369.sn12-dukkhavagga': 'Dukkhavagga'}
REG = json.load(open(f'{H}/edited/regular_hunks.json'))['hunks']
c = sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro', uri=True)
seq = collections.defaultdict(list); P = {}
for su, s, t in c.execute("select sutta_id, segment_id, txt from texts where kind='root' order by sutta_id, ord"):
    if s not in P: P[s] = t or ''; seq[su].append(s)
pos = {s: (su, i) for su, l in seq.items() for i, s in enumerate(l)}
cur = audit_diff.load(f'{H}/edited/sujato+edited+o/**/*.json'); cur.update(audit_diff.load(f'{H}/edited/brahmali+edited+o/**/*.json'))
orig = audit_diff.originals()
A = {json.loads(l)['id']: json.loads(l) for l in open(f'{H}/edited/annotations.jsonl')}
changed = {k for k, v in cur.items() if orig.get(k) is not None and orig[k].strip() != v.strip()}
fails = 0
def check(name, bad, show=lambda x: x):
    global fails
    bad = list(bad); fails += bool(bad)
    print(('OK  ' if not bad else 'FAIL'), name, '' if not bad else f'{len(bad)}: ' + '; '.join(str(show(x)) for x in bad[:8]))

# 1
suttas = {k.split(':')[0] for k in cur}
check('1 same segments as the originals', sorted({k for k in orig if k.split(':')[0] in suttas} ^ set(cur)))
# 2
def win(k, n=3):
    su, i = pos[k]; return ' '.join(P[q] for q in seq[su][max(0, i - n):i + n + 1])
check('2 changed line has dukkha in the Pali (line / ±3 / …pe…)',
      sorted(k for k in changed if k not in NAMES and (k not in pos or not (DK.search(win(k)) or 'pe…' in win(k)))))
# 3
check('3 irregular hunk is labelled recast',
      sorted(k for k in changed if 'recast' not in A.get(k, {}).get('change_type', [])
             and [list(h) for h in recast_check.hunks(orig[k], cur[k])] not in ([], REG.get(k))))
# 4
check('4a changed line has an annotation', sorted(changed - set(A)))
check('4b annotation is a changed line', sorted(set(A) - changed))
# 7 (and 5) on the review sheet
f = tempfile.NamedTemporaryFile(suffix='.csv', delete=False).name
subprocess.run([sys.executable, f'{H}/scripts/review_sheet.py', f], check=True, stdout=subprocess.DEVNULL)
rows = list(csv.DictReader(open(f))); os.unlink(f)
check('5 no suffering / stress left in substituted / unchanged lines',
      [r['ref'] for r in rows if r['status'].startswith(('substituted', 'unchanged')) and BAD.search(r['translation (substituted)']) and r['ref'] not in BAD_OK])
# 6
db = {s: t for s, t in c.execute("select segment_id, txt from texts where translator in ('sujato+edited+o', 'brahmali+edited+o')")}
check('6 test DB = edited files', sorted(k for k, v in cur.items() if '-name:' not in k and (db.get(k) or '').strip() != v.strip()))
st = collections.Counter(r['status'] for r in rows); res = collections.Counter(r['result'] for r in rows)
sub = sum(v for k, v in st.items() if k.startswith('substituted')); unch = sum(v for k, v in st.items() if k.startswith('unchanged'))
empty = sum(v for k, v in st.items() if k.startswith(('term only', 'not dukkha')))
check('7a passed + open + failed = substituted + unchanged', [] if res['passed'] + res['open'] + res['failed'] == sub + unch else [f"passed {res['passed']} open {res['open']} failed {res['failed']} vs {sub}+{unch}"])
check('7b result term only / not dukkha = status, none empty', [] if res['term only'] + res['not dukkha'] == empty and not res[''] else [f"term only {res['term only']} not dukkha {res['not dukkha']} empty {res['']} vs {empty}"])
TERM = [r for r in rows if r['status'].startswith('term only')]
check('7d every term-only row shows the form (alone, or appended in [ ] to the translator\'s line)',
      [r['ref'] for r in TERM if not r['form required by the Pali'] or not r['translation (substituted)'].strip()
       or (r['translation (original)'] and not r['translation (substituted)'].endswith(']'))])
sukha_only = sum(bool(r['translation (original)']) and re.sub(r' \[[^\]]*\]$', '', r['translation (substituted)']) != r['translation (original)'] for r in TERM)
body = len(changed) - len(NAMES)
check('7c substituted rows + term-only rows with sukha swapped = changed lines (headings apart)',
      [] if sub + sukha_only == body else [f'sheet {sub}+{sukha_only} vs changed {body}'])
print(f"\nrows {len(rows)}; substituted {sub}; unchanged {unch}; empty {empty}; passed {res['passed']}; open {res['open']}; failed {res['failed']}; "
      f"recast {sum('recast' in a['change_type'] for a in A.values())}")
for k, v in sorted(st.items()): print(f'  {v:5}  {k}')
sys.exit(1 if fails else 0)
