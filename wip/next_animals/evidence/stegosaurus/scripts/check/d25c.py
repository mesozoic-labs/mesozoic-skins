import json
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
S=json.load(open(E+'work_check/d25_s006.json')); d=json.load(open(E+'skeleton.json'))
def sheet(n):
    c,st=S[n]; return {tuple(map(int,k.split(','))):v for k,v in c.items()},st
def dump(n,rows=None):
    c,st=sheet(n); col=st[0][1]; print('##',n)
    for r in sorted({k[0] for k in c}):
        a=c.get((r,1),''); b=c.get((r,2),''); v=c.get((r,col),'')
        if v!='' and (rows is None or rows(r)): print('  %3d'%r,a[:60],'|',b[:20] if not b.replace('.','').replace('E','').replace('-','').isdigit() else '','|',v[:40])
import sys
for n in sys.argv[1:]: dump(n)
