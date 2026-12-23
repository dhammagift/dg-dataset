#!/usr/bin/env python3
"""Put the edited copies into the TEST site's dg.db (test.dhamma.gift only) as their own translators:
en / sujato+edited+o and en / brahmali+edited+o, source 'dgother', same ord as the originals.
Reversible: --remove deletes exactly these rows. A rebuild of dg.db drops them (run this again then).
Never for prod."""
import glob, json, os, sqlite3, sys
DB = '/var/www/dg-node-test/dg.db'
ED = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'edited')
TR = {'sujato+edited+o': 'sujato', 'brahmali+edited+o': 'brahmali'}
c = sqlite3.connect(DB, timeout=60)
with c:
    c.execute("DELETE FROM texts WHERE kind='translation' AND lang='en' AND translator IN (?, ?)", tuple(TR))
    if '--remove' in sys.argv: print('removed'); sys.exit()
    n = 0
    for tr, orig in TR.items():
        ords = {s: (sid, o) for s, sid, o in c.execute("SELECT segment_id, sutta_id, ord FROM texts WHERE kind='translation' AND lang='en' AND translator=?", (orig,))}
        rows = []
        for f in glob.glob(f'{ED}/{tr}/**/*.json', recursive=True):
            for s, t in json.load(open(f)).items():
                if s in ords and (t or '').strip():
                    rows.append((ords[s][0], s, ords[s][1], 'translation', 'en', tr, 'dgother', t))
        c.executemany("INSERT INTO texts (sutta_id, segment_id, ord, kind, lang, translator, source, txt) VALUES (?,?,?,?,?,?,?,?)", rows)
        n += len(rows); print(tr, len(rows))
print('total', n)
