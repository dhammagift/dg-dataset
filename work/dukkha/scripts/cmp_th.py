import json,glob,os,re,collections
S='/tmp/claude-0/-home-user-offline-data/eaa7c866-0c95-5f6e-bcf5-556a05d50051/scratchpad'
MS=S+'/src/bilara-data/root/pli/ms'; DG=S+'/wt-main/dhammagift/root/pli'
def cnt(t):
    t=re.sub(r"[\s\-'’‘]",'',(t or '').lower()).replace('dukh','dukkh').replace('dukkkh','dukkh'); t=re.sub(r'udukkhal','',t); return t.count('dukkh')
PEY=re.compile(r'…|\bpe\b|-pe-|\.\.\.|\. \. \.',re.I)
rows=json.load(open(S+'/ds/skeleton.json'))
ids={r['id'] for r in rows}
res={'bjt':collections.Counter(),'my':collections.Counter()}; ex=collections.defaultdict(list)
cache={}
def ed(e,s):
    if (e,s) not in cache:
        f=glob.glob(MS+f'/**/{s}_root-pli-ms.json',recursive=True)
        rel=os.path.relpath(f[0],MS) if f else None
        p=os.path.join(DG,e,rel.replace('root-pli-ms','root-pli-'+e)) if rel else ''
        cache[(e,s)]=(json.load(open(p)) if p and os.path.exists(p) else {}, list(json.load(open(f[0]))) if f else [])
    return cache[(e,s)]
for r in rows:
    if r['kind']=='heading': continue
    th=r['editions'].get('SR','')
    n_th=cnt(th)
    if not n_th: continue
    s=r['id'].rsplit(':',1)[0]
    for e,nm in [('bjt','BJT'),('my','VRI')]:
        t=r['editions'].get(nm,'')
        if cnt(t)>=n_th: res[e]['same']+=1; continue
        d,keys=ed(e,s)
        if not d: res[e]['no file']+=1; continue
        if not t: why='empty line'
        elif PEY.search(t) or PEY.search(th): why='abbreviated (pe)'
        else:
            i=keys.index(r['id']) if r['id'] in keys else -1
            win=' '.join((d.get(keys[j]) or '') for j in range(max(0,i-2),min(len(keys),i+3)))
            thwin=None
            why='in a neighbour line' if cnt(win)>=n_th+cnt(win)-cnt(t)-0 and cnt(win)>cnt(t) else 'fewer dukkha'
        res[e][why]+=1; ex[(e,why)].append((r['id'],n_th,cnt(t),th[:70],t[:70]))
for e in res: print(e,dict(res[e]))
for e in ['bjt','my']:
    print('==',e,'fewer dukkha:',len(ex[(e,'fewer dukkha')]))
    for x in ex[(e,'fewer dukkha')][:40]: print('  ',x)
