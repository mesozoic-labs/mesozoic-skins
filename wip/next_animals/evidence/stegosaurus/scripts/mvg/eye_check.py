"""Eye sockets (skeleton.json, skull_points: 2.598 / +-0.062 / 1.193) in every named pose (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec
from poses import *
from rear import com
nk=lambda a,b:{**{k:a for k in REAR},**{k:b for k in FRONT}}
r=lambda v:[round(float(a),2) for a in v]
def show(n,p,dz=0): print('%-34s beak %s eyeL %s eyeR %s'%(n,r(p['beak']+[0,0,dz]),r(p['eyeL']+[0,0,dz]),r(p['eyeR']+[0,0,dz])))
X,p=pose(); show('standing',p)
s,q=foreleg(3); L={k:dict(upper=q[0],lower=q[1]) for k in('LF','RF')}; X,p=pose(nup=nk(-6,-3),skull_up=15,jaw=12,pitch=3,limb=L); show('feeding low',p)
X,p=pose(nup=nk(-7,-3),skull_up=0,pitch=5); show('ground contact',p)
for a,b,sk in((1,3,10),(1,3,15),(2,4,15)): X,p=pose(nup=nk(a,b),skull_up=sk); show('neck up %g/%g skull %g'%(a,b,sk),p)
for w,sk in((4,0),(6,15),(7,0),(8.5,0)): X,p=pose(nleft={k:w for k in ALL},skull_left=sk); show('neck left %g skull %g'%(w,sk),p)
s,q=foreleg(1.5,wx=1.22,out=12); L={k:dict(upper=q[0],lower=q[1],out=12) for k in('LF','RF')}
X,p=pose(nleft={k:5 for k in ALL},skull_left=15,nup={k:.8 for k in FRONT},pitch=1.5,limb=L); show('strike',p)
X,p=pose(nup=nk(-7,-4),skull_up=-25); show('neck fully down, skull down',p)
