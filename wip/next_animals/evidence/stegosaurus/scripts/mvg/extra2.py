import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec
from poses import *
r=lambda v:[round(float(a),2) for a in v]
def nk(rear,front): return {**{k:rear for k in REAR},**{k:front for k in FRONT}}
for nm,t in(('tail up 2',[(2,46,2.)]),('tail up 1',[(2,46,1.)]),('tail down 2',[(2,46,-2.)]),('tail down 3 on Cd2-Cd12',[(2,12,-3.)]),('tail down 4 Cd2-9',[(2,9,-4.)])):
    X,p=pose(tup=tab(t)); m=(PT=='axial')&(X[:,0]<-.4); print(nm,'tip',r(p['tail_tip']),'spike tips',{k:r(p['spike_'+k]) for k in('L1','R1','L2','R2')},'lowest point of tail bones %.2f'%X[m][:,2].min())
for a,b,sk,j in((2,4,15,0),(2,4,15,20),(1,3,10,0),(0,0,0,20),(0,0,15,0),(0,0,-25,0),(-7,-4,-25,0),(-6,-3,15,0)):
    X,p=pose(nup=nk(a,b),skull_up=sk,jaw=j); d=p['beak']-p['head']; print('neck rear/front',a,b,'skull',sk,'jaw',j,'beak',r(p['beak']),'eye',r(p['eye']),'head axis down %.0f'%np.degrees(np.arctan2(-d[2],d[0])))
    if j:
        q=X[PT=='jaw']; print('   jaw front end',r(q[np.argmax(q[:,0])]))
# jaw gape at the tips for 20 deg
import json as js
h=np.array(J['jaw_joint']); b=np.array(J['beak_tip']); print('jaw length %.3f'%np.linalg.norm(b-h),'gape at the tip for 12,15,20,25 deg',[round(2*np.linalg.norm(b-h)*np.sin(np.radians(g/2)),3) for g in(12,15,20,25)])
# balance: centre of mass in the poses, segments of Dempsey placed on my joints
print('joints',{k:r(v) for k,v in J.items() if hasattr(v,'__len__') and len(v)==3})
