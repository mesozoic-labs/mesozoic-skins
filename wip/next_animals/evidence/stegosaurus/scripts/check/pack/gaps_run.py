"""Smallest gaps between plates for limits and named poses, from the draft pack alone; results are kept in work_check/part4/gaps.json.
Usage: gaps_run.py [first] [last] (numbers of the list)"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
import json, os, time, numpy as np
from geo import *; import part4b as M
OUT=B+'work_check/part4/gaps.json'
def lim(rows,i): return lambda k: M.piece(rows,k,i)
def tests():
    ns,nu,nd=[lim(M.NECK,i) for i in(2,3,4)]; ts,tu,td=[lim(M.TAIL,i) for i in(2,3,4)]; o={}
    nk=lambda s,u,d=0: (lambda k:(s*ns(k),u*nu(k)-d*nd(k))); tl=lambda s,u,d=0: (lambda k:(s*ts(k),u*tu(k)-d*td(k)))
    o['standing']=({},{})
    for n,a in dict([('neck left',(1,0,0)),('neck right',(-1,0,0)),('neck up',(0,1,0)),('neck down',(0,0,1)),('neck half up + half left',(.5,.5,0)),('neck half up + half right',(-.5,.5,0)),('neck down + left',(1,0,1)),('neck down + right',(-1,0,1)),('NOT ALLOWED neck fully up + left',(1,1,0))]).items(): o[n]=(dict(neck=nk(*a)),dict(neck=(a[0],a[1]-a[2])))
    for n,b in (('back + neck left',1),('back + neck right',-1)): o[n]=(dict(neck=nk(b,0),back=(2*b,0)),dict(neck=(b,0),back=(b,0)))
    o['back + neck up']=(dict(neck=nk(0,1),back=(0,2)),dict(neck=(0,1),back=(0,1))); o['back + neck down']=(dict(neck=nk(0,0,1),back=(0,-3)),dict(neck=(0,-1),back=(0,-1)))
    for n,a in dict([('tail left',(1,0,0)),('tail right',(-1,0,0)),('tail up',(0,1,0)),('tail down',(0,0,1)),('tail up + left',(1,1,0)),('tail up + right',(-1,1,0)),('tail down + left',(1,0,1)),('tail down + right',(-1,0,1))]).items(): o[n]=(dict(tail=tl(*a)),dict(tail=(a[0],a[1]-a[2])))
    L=[(n,'full',v[0]) for n,v in o.items()]+[('rig '+n,'rig',v[1]) for n,v in o.items()]+[('named '+p['key'],'full',M.args(p)) for p in M.POSES]
    return L
def run(A,L):
    Q={h:{n:A.plate(n,h) for n in A.plates} for h in(False,True)}; body={n:p['rig_body'] for n,p in A.plates.items()}; res={}
    for name,kind,kw in L:
        t=time.time(); T=A.pose(**kw) if kind=='full' else A.rig_pose(**kw); r={}
        key='v'
        if kind=='rig':
            for h in Q:
                for n in Q[h]: Q[h][n]['body']=body[n]
            key='body'
        g={h:A.plate_gaps(T,h,key=key,Q=Q[h]) for h in Q}
        res[name]={'bone':[[a[1],round(a[0])] for a in g[False][:2]],'horn':[[a[1],round(a[0])] for a in g[True][:2]]}; print(name,res[name],'%.1f s'%(time.time()-t),flush=True)
    return res
if __name__=='__main__':
    A=Animal(evidence(B+'work_check/part4/draft.json')); L=tests(); a,b=(int(q) for q in sys.argv[1:3]) if len(sys.argv)>2 else (0,len(L)); old=json.load(open(OUT)) if os.path.exists(OUT) and a else {}; t0=time.time()
    for l in L[a:b]:
        if time.time()-t0>45: print('stopped before',l[0],L.index(l)); break
        old.update(run(A,[l])); json.dump(old,open(OUT,'w'),indent=0)
    print(len(L),'tests in all, done',len(old))
