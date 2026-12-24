# merges scripts/surf/p*.py into surface.json and checks it
import sys, glob, json, importlib, os
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
sys.path.insert(0,D+'scripts/surf')
import common as c
REC={}; SKIN=[]; COL=[]; PZ=[]; SZ=[]
for f in sorted(glob.glob(D+'scripts/surf/p*.py')):
    mod=importlib.import_module(os.path.basename(f)[:-3])
    if hasattr(mod,'REC'): REC.update(mod.REC)
ids={x['id'] for x in c.SRC}
bad=set()
for x in c.M+c.S:
    for t in str(x['source']).replace(';',',').split(','):
        t=t.strip()
        if t and t not in ids: bad.add(t)
print('source ids without entry:',sorted(bad))
# every outline gets 'points' = one plain list of [x,y]; sets of shapes keep all of them in 'polygons' (named), their hull becomes 'points'
import math
def simple(P): return isinstance(P,list) and len(P)>0 and all(isinstance(q,(list,tuple)) and len(q)==2 and all(isinstance(v,(int,float)) for v in q) for q in P)
def hull(P):
    P=sorted(set(map(tuple,P))); cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0]); L=[]; U=[]
    for q in P:
        while len(L)>1 and cr(L[-2],L[-1],q)<=0: L.pop()
        L.append(q)
    for q in reversed(P):
        while len(U)>1 and cr(U[-2],U[-1],q)<=0: U.pop()
        U.append(q)
    return [list(q) for q in L[:-1]+U[:-1]]
for k,o in c.OUT.items():
    P=o['points']
    if simple(P): continue
    if isinstance(P,dict): poly=dict(P)
    elif isinstance(P[0],dict):
        poly={}; o['ellipses']=P
        for i,e in enumerate(P):
            a=math.radians(e['angle_deg']); poly['ossicle_%03d'%i]=[[round(e['centre'][0]+e['long']/2*math.cos(t_)*math.cos(a)-e['short']/2*math.sin(t_)*math.sin(a),1),round(e['centre'][1]+e['long']/2*math.cos(t_)*math.sin(a)+e['short']/2*math.sin(t_)*math.cos(a),1)] for t_ in [2*math.pi*j/16 for j in range(16)]]
    elif len(P[0])==5 and not isinstance(P[0][0],list):
        o['rows']=P; o['points']=[[r[0],r[1]] for r in P]+[[r[0],r[2]] for r in P[::-1]]; o['note']+='. points = side view outline made from the rows [x, top z, bottom z, left y, right y], which are kept in rows'; continue
    else: poly={'shape_%02d'%i:q for i,q in enumerate(P)}
    o['polygons']=poly; o['points']=hull([q for v in poly.values() for q in v]); o['note']=o.get('note','')+(' ' if o.get('note','') else '')+'polygons = every single shape (%d); points = only the line round all of them.'%len(poly)
assert all(simple(o['points']) for o in c.OUT.values()),[k for k,o in c.OUT.items() if not simple(o['points'])]
J=dict(about=c.__dict__.get('ABOUT',{}),measurements=c.M,outlines=c.OUT,statements=c.S,sources=c.SRC,figures=c.FIG,not_found=c.NF,conflicts=c.CON,recommendation=REC)
t=json.dumps(J,indent=1,ensure_ascii=False); json.loads(t)
open(D+'surface.json','w').write(t)
print('surface.json',len(t)//1024,'KB; measurements',len(c.M),'outlines',len(c.OUT),'statements',len(c.S),'sources',len(c.SRC),'figures',len(c.FIG),'conflicts',len(c.CON),'not_found',len(c.NF),'rec keys',list(REC))
for f in c.FIG:
    if not os.path.exists(f['path']): print('MISSING FIGURE',f['path'])
