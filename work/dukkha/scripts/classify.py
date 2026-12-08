import json,glob,os,re,collections,difflib
S='/tmp/claude-0/-home-user-offline-data/eaa7c866-0c95-5f6e-bcf5-556a05d50051/scratchpad'
MS=S+'/src/bilara-data/root/pli/ms'; DG=S+'/wt-main/dhammagift/root/pli'
CODE={'SR':'th','BJT':'bjt','VRI':'my','MS05':'mso','PTS':'pts'}
def loose(t): return re.sub(r"[\s\-'’‘]",'',(t or '').lower()).replace('ṃ','ṁ')
def cnt(t):
    t=loose(t).replace('dukh','dukkh').replace('dukkkh','dukkh'); t=re.sub(r'udukkhal','',t); return t.count('dukkh')
PEY=re.compile(r'…|\bpe\b|-pe-|\.\.\.|\. \. \.',re.I)
def words(t): return [re.sub(r'[^a-zāīūṁṃṅñṭḍṇḷ]','',w.lower()) for w in (t or '').split()]
rows=json.load(open(S+'/ds/skeleton.json'))
files={}
for f in glob.glob(MS+'/**/*.json',recursive=True):
    for k in json.load(open(f)): files.setdefault(k.rsplit(':',1)[0],f)
cache={}
def seglist(nm,s):
    key=(nm,s)
    if key not in cache:
        f=files[s]; keys=list(json.load(open(f)))
        if nm=='MS': d=json.load(open(f))
        else:
            p=os.path.join(DG,CODE[nm],os.path.relpath(f,MS).replace('root-pli-ms','root-pli-'+CODE[nm]))
            d=json.load(open(p)) if os.path.exists(p) else {}
        cache[key]=(d,keys)
    return cache[key]
stat=collections.Counter()
for r in rows:
    r['edition_variants']=[]
    c=r['dukkha_counts']
    if not c: continue
    s=r['id'].rsplit(':',1)[0]; main=r['pali_source']; mt=r['editions'][main]; mn=cnt(mt)
    for nm,t in r['editions'].items():
        if nm==main or nm not in c: continue
        n=cnt(t)
        if n==mn: continue
        d,keys=seglist(nm,s)
        i=keys.index(r['id'])
        win=sum(cnt(d.get(keys[j],'')) for j in range(max(0,i-2),min(len(keys),i+3)))
        dm,_=seglist(main,s); mwin=sum(cnt(dm.get(keys[j],'')) for j in range(max(0,i-2),min(len(keys),i+3)))
        if PEY.search(t) or PEY.search(mt): kind='сокращение (…pe…)'
        elif not t.strip(): kind='строка пустая (текст в соседней)'
        elif win==mwin: kind='текст в соседней строке'
        elif difflib.SequenceMatcher(None,re.sub('dukk?h','',loose(mt)),re.sub('dukk?h','',loose(t)),autojunk=False).ratio()<0.75: kind='строки изданий не совпадают (выравнивание)'
        else:
            # word-level: dukkha word in one edition aligned with a non-dukkha word in the other
            a,b=words(mt),words(t)
            sm=difflib.SequenceMatcher(None,a,b,autojunk=False); kind=None; detail=''
            for op,i1,i2,j1,j2 in sm.get_opcodes():
                if op=='equal': continue
                A=' '.join(a[i1:i2]); B=' '.join(b[j1:j2])
                if cnt(A)==cnt(B): continue
                if op=='replace':
                    if difflib.SequenceMatcher(None,re.sub('dukk?h','D',A),re.sub('dukk?h','D',B)).ratio()>0.7 and abs(len(A)-len(B))<=3: kind='опечатка издания'
                    else: kind='другое слово'
                    detail=f'{A} / {B}'
                else:
                    kind='слово есть не во всех изданиях'; detail=(A or B)
                break
            kind=kind or 'другое'
        stat[kind]+=1
        r['edition_variants'].append((nm,kind,t))
json.dump(rows,open(S+'/ds/skeleton.json','w'),ensure_ascii=False,indent=0)
print(stat)
real=[r for r in rows if any(k in ('другое слово','слово есть не во всех изданиях','опечатка издания','другое') for _,k,_ in r['edition_variants'])]
print('rows with real edition variants',len(real))
