# Apply accepted label fixes from web Gemini (gemini_web/results/result_NN.json) to edited/terms.json.
# Each fix applies only if the current value still equals "now"; every change is logged to edited/terms_changes.jsonl.
import json, sys
T = json.load(open('edited/terms.json'))
log = open('edited/terms_changes.jsonl', 'a')
for fn in sys.argv[1:]:
    for f in json.load(open(fn)):
        e = T.get(f['id'])
        if e is None or str(e.get(f['field'])).replace('; ', ', ') != str(f['now']).replace('; ', ', '):
            print('skip (mismatch)', f['id'], f['field']); continue
        v = f['fix'] if f['field'] != 'not_dukkha' else f['fix'] in (True, 'true')
        e[f['field']] = v
        log.write(json.dumps({'id': f['id'], 'field': f['field'], 'before': f['now'], 'after': v, 'by': f'web Gemini, checked by Claude ({fn})'}, ensure_ascii=False) + '\n')
        print('ok', f['id'], f['field'], '->', v)
json.dump(T, open('edited/terms.json', 'w'), ensure_ascii=False, indent=1)
