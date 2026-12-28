"""Do the bones lie inside the flesh? Reads json only."""
import json, sys, math
import numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
R=json.load(open(P+'skeleton.json'))['recommendation']
st=sorted(R['body_stations'],key=lambda s:s['x']); X=np.array([s['x'] for s in st])
def at(x,k): return float(np.interp(x,X,[s[k] for s in st]))
nst=sorted(R['neck_stations_vertical']['stations'],key=lambda s:s['x']); NX=np.array([s['x'] for s in nst])
def nat(x,k): return float(np.interp(x,NX,[s[k] for s in nst]))
def section(x):
    if x<=X[-1]: return [at(x,k) for k in ('top','bottom','half_width','widest_at_z')]
    return [nat(x,k) for k in ('top','bottom','half_width','widest_at_z')]
def inside_trunk(p,n=2.25):
    x,y,z=p
    if x<X[0] or x>NX[-1]: return None
    t,b,w,c=section(x)
    h=(t-c) if z>=c else (c-b)
    return (abs(y)/w)**n+(abs(z-c)/h)**n      # <=1 inside
def seg_inside(p,L):
    a=np.array(L['from_joint']); c=np.array(L['to_joint']); H=np.linalg.norm(c-a); ax=(c-a)/H; p=np.array(p,float)
    t=(p-a)@ax/H
    if t<-0.05 or t>1.05: return None
    s=[q['at'] for q in L['slices']]; g=lambda k: np.interp(min(max(t,s[0]),s[-1]),s,[q[k] for q in L['slices']])
    fd=np.array(L['front_direction']); v=p-(a+t*(c-a)); f=v@fd; o=v[1]
    F=g('front') if f>=0 else g('rear'); O=g('outer') if o>=0 else g('inner')
    return (abs(f)/F)**2.1+(abs(o)/O)**2.1
bad=[]
for q in R['bony_points']['points']:
    p=q['position']; r=[]
    v=inside_trunk(p); 
    if v is not None: r.append(('trunk',v))
    for k in ('thigh','shank','metatarsus','upper_arm','forearm'):
        w=seg_inside(p,R['limb_slices'][k])
        if w is not None: r.append((k,w))
    best=min(r,key=lambda z:z[1]) if r else None
    if best is None or best[1]>1.0: bad.append((q['name'],p,best))
print(len(R['bony_points']['points']),'points; outside the flesh:',len(bad))
for b in bad: print(b)
print('--- placed outlines (side view)')
for k,v in R['placed_outlines_side']['outlines'].items():
    print(k,{a:(len(b) if isinstance(b,list) else str(b)[:200]) for a,b in v.items()})
    pts=np.array(v['points'],float); pts=pts if pts.ndim==2 else None
    if pts is None: continue
    up=max((p[1]-section(p[0])[0]) for p in pts if X[0]<=p[0]<=NX[-1]); lo=max((section(p[0])[1]-p[1]) for p in pts if X[0]<=p[0]<=NX[-1])
    print('   highest above the skin line',round(up,3),'lowest below the belly line',round(lo,3),'x',pts[:,0].min(),pts[:,0].max(),'z',pts[:,1].min(),pts[:,1].max())
print('--- ribs')
m=0
for k,l in R['ribs']['lines'].items():
    v=[inside_trunk(p) for p in l]; print(k,'max',round(max(v),2),end='; ')
print()
