import re, json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
L=open(B+'papers/maidment2015/paper.txt').read().split('\n')
d=json.load(open(B+'skeleton.json'))
J=[m for m in d['measurements'] if m['source']=='M15']
def norm(s): return re.sub(r'[^a-z0-9]+',' ',s.lower()).strip()
# table 2
i0=[i for i,l in enumerate(L) if l.startswith('Table 2')][0]
el=None; rows=[]
hdr=[l for l in L[i0:i0+6] if 'Total Length' in l][0]
cx=[hdr.index('Total Length'),hdr.index('Length of capitulum'),hdr.index('Length of tuberculum')]
for l in L[i0+4:i0+50]:
    if 'journal.pone' in l: break
    m=re.match(r'\s*((?:Atlas|Axis|Cervical|Dorsal) rib ?\d*)?\s+(Left|Right)\s+(.*)$',l)
    if not m: continue
    if m.group(1): el=m.group(1).strip()
    off=m.start(3)
    for n in re.finditer(r'\d+',l[off:]):
        c=off+n.start(); k=min(range(3),key=lambda i:abs(cx[i]+8-c))
        rows.append((el,m.group(2).lower(),['total length','length of capitulum','length of tuberculum'][k],int(n.group())))
T2={m['what']:m for m in J if m['where']=='Table 2'}
bad=0
for e,s,k,v in rows:
    w=f'{e}, {s}, {k}'
    if w not in T2: print('T2 missing',w,v); bad+=1; continue
    if T2[w]['value']!=v: print('T2 diff',w,v,T2[w]['value']); bad+=1
    T2.pop(w)
print('T2 rows',len(rows),'bad',bad,'left over',[ (k,v['value']) for k,v in T2.items()])
# table 3
rows=[]
for i0 in [i for i,l in enumerate(L) if l.startswith('Table 3')]:
    if 'Table 3.' == L[i0].strip(): continue
    for l in L[i0+1:i0+60]:
        if 'journal.pone' in l or '(Continued)' in l and 'Table' not in l: break
        p=re.split(r'\s{2,}',l.strip())
        if len(p)>=3 and re.match(r'\d+',p[-1]) : rows.append((p[0],p[1],p[-1]))
T3=[m for m in J if m['where']=='Table 3']
print('T3 rows in the paper',len(rows),'json',len(T3))
used=set();bad=0
for e,k,v in rows:
    n=int(re.match(r'\d+',v).group())
    cand=[m for m in T3 if m['value']==n and m['id'] not in used]
    ew=set(norm(e).split()); 
    best=None;bs=-1
    for m in cand:
        w=set(norm(m['what']).split()); sc=len(w&(ew|set(norm(k).split())))
        if sc>bs: bs=sc;best=m
    if not best: print('T3 no match',e,k,v); bad+=1; continue
    used.add(best['id'])
    if norm(f'{e} {k}')!=norm(best['what']): print('T3 wording:',e,'|',k,'|',v,'<->',best['what'])
print('bad',bad,'unused',[(m['what'],m['value']) for m in T3 if m['id'] not in used])
for t in ('Table 4','Table 5'):
    print(t)
    for m in J:
        if m['where']==t: print('  ',m['what'],m['value'],m['note'])
