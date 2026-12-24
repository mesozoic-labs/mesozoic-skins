import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import io,contextlib,json
with contextlib.redirect_stdout(io.StringIO()):
    from sk_joints import *
    from sk_straight import *
from sk_straight import locate
hipk=locate(P0[:2]*mm); hdh=np.degrees(np.arctan2(FH[1],FH[0]))
def mv(P,k,h):
    P=np.atleast_2d(P); a=np.radians(-h); c,s_=np.cos(a),np.sin(a); d=P[:,:2]-np.array([PX[k],PY[k]])
    return np.c_[(s[hipk]-s[k])+c*d[:,0]-s_*d[:,1],s_*d[:,0]+c*d[:,1],P[:,2]]
kf=locate(np.array([1150,171.])); hf=hd[kf]
def g(rs,pts,front=False):
    P_,o,f_,l_,a_,L=fr(rs); q=np.array([o+f_*x+l_*y+a_*z for x,y,z in pts]); return mv(q,kf,hf) if front else mv(q,hipk,hdh)
R={}
R['hip_R']=g([5],[(20,102,383)])[0]; R['hip_L']=g([27],[(-6,-103,387)])[0]
R['knee_R']=g([5],[(0,10,-411)])[0]; R['knee_L']=g([27],[(-3,-10,-376)])[0]
R['tibtop_R']=g([6],[(0,20,245)])[0]; R['ankle_R']=g([6],[(5,20,-233)])[0]
R['tibtop_L']=g([20],[(0,0,240)])[0]; R['ankle_L']=g([20],[(0,-20,-224)])[0]
R['shoulder_R']=g([19],[(-25,75,181)],True)[0]; R['elbow_R']=g([19],[(0,5,-176)],True)[0]
R['elbow_fore_R']=g([43,59],[(20,0,178)],True)[0]; R['wrist_R']=g([43,59],[(-5,0,-205)],True)[0]
for k,v in R.items(): print('%-13s x %6.0f y %6.0f z %6.0f'%(k,*v))
D=lambda a,b:np.linalg.norm(R[a]-R[b])
for a,b in (('hip_R','hip_L'),('hip_R','knee_R'),('hip_L','knee_L'),('knee_R','tibtop_R'),('knee_L','tibtop_L'),('knee_R','ankle_R'),('knee_L','ankle_L'),('tibtop_R','ankle_R'),('tibtop_L','ankle_L'),('shoulder_R','elbow_R'),('elbow_R','elbow_fore_R'),('elbow_R','wrist_R'),('elbow_fore_R','wrist_R'),('hip_R','shoulder_R')): print(a,b,round(D(a,b)))
json.dump({k:v.tolist() for k,v in R.items()},open(OUT+'mount_joints.json','w'),indent=1)
