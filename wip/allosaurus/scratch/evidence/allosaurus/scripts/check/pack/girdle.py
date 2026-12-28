"""Shoulder blade turned from 45 to 30 degrees against the line of the hips (decision of the check, see corrections); writes work_check/girdle.json"""
import json,sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
import numpy as np
from geom import *
S=json.load(open(F+'skeleton.json'))['recommendation']; H=json.load(open(F+'head.json'))['recommendation']; A=Animal(S,H)
J=np.array([1.310,1.423]); a=np.radians(15); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); turn=lambda p:(np.asarray(p,float)-J)@R.T+J
o=np.array(S['placed_outlines_side']['outlines']['shoulder_blade_and_coracoid']['points']); n=turn(o)
def cover(P):
    out=[]
    for x,z in P:
        if x<=A.X[-1]:
            t,b,w,c=A.sec(x); out.append((min(t-z,z-b),x,z))
    return min(out)
print('old',cover(o),'new',cover(n)); print('blade runs from',n.min(0).round(3),n.max(0).round(3))
pts={}
for p in S['bony_points']['points']:
    if any(w in p['name'] for w in('blade','coracoid','acrom','wish')):
        q=p['position']; x,z=turn([q[0],q[2]]); pts[p['name']]=[round(float(x),3),q[1],round(float(z),3)]
# side distance of the blade: on the ribs. rib surface at the place of the blade
rib=np.array([q for k,v in S['ribs']['lines'].items() for q in v]);
def rib_y(x,z):
    d=np.hypot(rib[:,0]-x,rib[:,2]-z); k=np.argsort(d)[:4]; return float(np.average(rib[k,1],weights=1/(d[k]+.01)))
for k,v in pts.items():
    x,y,z=v; t,b,w,c=A.sec(min(x,A.X[-1])); h=t-c if z>=c else c-b; f=1-(abs(z-c)/h)**A.n if h>0 else 0; ys=w*max(f,0)**(1/A.n); print('%-60s'%k,v,'skin at y',round(ys,3),'rib at y',round(rib_y(x,z),3),'top',round(t,3),'bottom',round(b,3))
json.dump(dict(outline=n.round(4).tolist(),points=pts),open(F+'work_check/girdle.json','w'))
