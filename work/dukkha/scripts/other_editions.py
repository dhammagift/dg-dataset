#!/usr/bin/env python3
"""Lines where dukkha stands in another edition (SR, BJT, VRI, MS05, PTS) but not in MS, the text the translations
follow -> edited/other_editions.json. Keeps a word whose neighbours fit the MS line or an MS line abbreviated with …pe…;
drops a word that stands, with its neighbours, in a neighbouring MS line (alignment overlap). Forms by rule."""
import gzip,json,csv,re,collections,sqlite3,unicodedata
H='/var/www/dg-dataset-dukkha/work/dukkha'
S=json.load(gzip.open(f'{H}/data/skeleton.json.gz'))
D={r['ref'] for r in csv.DictReader(open(f'{H}/dataset_lines.csv')) if not r['status'].startswith('term only: dukkha in another edition')}
c=sqlite3.connect('file:/var/www/dg-node-test/dg.db?mode=ro',uri=True)
MS={};seq=collections.defaultdict(list)
for su,s,t in c.execute("select sutta_id,segment_id,txt from texts where kind='root' order by sutta_id,ord"): MS[s]=t or ''; seq[su].append(s)
pos={s:(su,i) for su,l in seq.items() for i,s in enumerate(l)}
def toks(t): t=unicodedata.normalize('NFC',t.lower()).replace('ṃ','ṁ').replace('ṅ','ṁ'); return re.findall(r'[a-zāīūṁñṭḍṇḷ]+',t)
DK=re.compile(r'du(k)?kh(?!ar)'); NOTW=re.compile(r'^u?dukkhal|tindukkh|dukkhar|dukkhiṇ|dukkhaṭ')
def around(k,n=2):
    if k not in pos: return set()
    su,i=pos[k]; l=seq[su]; return set(toks(' '.join(MS[l[j]] for j in range(max(0,i-n),min(len(l),i+n+1)) if j!=i)))
def real(r):
    k=r['id']; ms=toks(MS.get(k,'')); msset=set(ms); nb2=around(k); pe=bool(re.search(r'pe…|…',MS.get(k,''))); out=[]
    for e,t in r['editions'].items():
        if e=='MS': continue
        tk=toks(t)
        for i,w in enumerate(tk):
            if not DK.search(w) or NOTW.search(w): continue
            nb=[tk[j] for j in (i-1,i+1) if 0<=j<len(tk)]
            spill=w in nb2 and all(x in nb2 for x in nb)          # the word and its neighbours stand in a neighbouring MS line
            if spill or w in msset: continue
            if not pe and len(tk)>3*max(len(ms),4): continue
            if pe and tk[:2]==ms[:2] or sum(x in msset for x in nb)>=2 or (sum(x in msset for x in nb)>=1 and len(set(tk)&msset)>=max(2,len(msset)//2)):
                out.append((e,w,' '.join(tk[max(0,i-4):i+5])))
    return out
m=[r for r in S if r['kind']=='dukkha' and r['id'] not in D]
keep=[(r,real(r)) for r in m]; keep=[(r,x) for r,x in keep if x]

RULES=[(r'evaṁdukkhaṁ', 'painful'),(r'^pe dukkhaṁ$', 'painful'),(r'dukkhanti yathābhūtaṁ', 'pain'),(r'adukkhaṁ asukhaṁ', 'neither painful nor pleasant'),(r'(paridevehi|parideva) dukkh', 'pain'),
 (r'dukkhotiṇṇo|dukkhapareto', 'swamped by pain, mired in pain'),(r'dukkhakkhandh', 'mass of pain'),(r'dukkhasmā', 'pain'),
 (r'taṁ dukkhaṁ vā|panāniccaṁ dukkhaṁ', 'painful'),(r'dukkhāya vā|sukhe dukkhe', 'pain'),(r'dukkhassantaṁ', 'pain'),
 (r'dhammā dukkhā', 'liable to pain'),(r'sukhaṁ dukkhaṁ', 'pain'),(r'samphasso dukkho', 'liable to pain')]+[(r'\bdukkhaṁ (bhante|āvuso)$|^(ti|vāti) dukkhaṁ (bhante|āvuso)', 'Painful'),(r'pahānā dukkhass', 'pain'),
 (r'bahudukkhā bahūpāyāsā', 'liable to much pain and discomfort'),(r'dukkh\w* vip[aā]ri', 'liable to pain'),
 (r'aniccato dukkhato|dukkhato (pe|rogato)', 'as liable to pain'),(r'(panāniccaṁ|niccaṁ|^) ?dukkhaṁ vā|vā dukkhaṁ vā', 'painful'),
 (r'dukkhaṁ so', 'what’s liable to pain'),(r'(tattha|kacci|me) dukkhā (pe|vedanā)', 'painful'),(r'sokaparidevadukkh', 'pain'),
 (r'taṁ dukkhaṁ yaṁ|yaṁ dukkhaṁ', 'liable to pain'),(r'adukkham', 'neither painful nor pleasant'),(r'dukkhī dummano|dukkhito', 'experiencing pain'),
 (r'sukhadukkh', 'pleasure and pain'),(r'ekantadukkhī', 'experiencing only pain'),(r'tattha bahudukkhāni', 'many pains'),
 (r'(sotaṁ|mano) dukkh', 'liable to pain'),(r'dukkhindriy', 'the faculty of pain'),(r'dukkhanirodhagāminī', 'the cessation of pain'),
 (r'dukkhakkhay', 'the ending of pain'),(r'dukkhasseso', 'pain'),(r'dukkhavedanīy', 'to be experienced as painful'),
 (r'(sukhañca|ahitāya|dukkhe ca|dukkhena ca|paccanubhūtaṁ|vaḍḍh|asahamāno|domanassaṁ|^pe dukkh|pajānāti dukkhaṁ|navamaṁ dukkhaṁ|paradukkh)', 'pain'),
 (r'(saññāya|vedanāya) dukkhāya', 'painful'),(r'bhikkhave dukkhā atītānāgatā|aniccā dukkhā', 'liable to pain'),
 (r'dukkhasminti', 'what’s liable to pain'),(r'imāya dukkhāya', 'painful')]
BAD=re.compile(r'dukkhiṇāya|dukkhaṭ|dve dukkhā|so dukkho so')  # BJT thag16.2 'so dukkho so vicakkhaṇo': misprint for dakkho
out={};left=[];dropped=[]
for r,x in keep:
    forms=[];words=[];e0=None
    for e,w,ctx in x:
        tk=ctx.split(); i=tk.index(w); key=' '.join(tk[max(0,i-1):i+2])
        if BAD.search(key): continue
        f=next((f for rx,f in RULES if re.search(rx,key)),None)
        if f is None: left.append((r['id'],key)); continue
        if re.sub('[mṃ]$','ṁ',w) in words: continue  # same word in another edition's spelling
        w=re.sub('[mṃ]$','ṁ',w)
        words.append(w); forms.append(f); e0=e0 or e
    if not words: dropped.append(r['id']); continue
    out[r['id']]={'edition':e0,'dukkha_in':r['dukkha_in'],'words':words,'pali_edition':r['editions'][e0],'en_term':', '.join(dict.fromkeys(forms))}
print(len(out),'left',left,'dropped',dropped)
json.dump({'_about':'Pali lines where dukkha stands in another edition (SR, BJT, VRI, MS05, PTS) but not in MS, the text the translations follow; scripts: forms by rule, owner 2026-12-23','lines':out},open(f'{H}/edited/other_editions.json','w'),ensure_ascii=False,indent=1)
