import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_pose3 import *
UP=[12,14.5,12,5.5,8.5,5,5,20]; DN=[-4.5,-7.5,-5.5,-13,-9.5,-10.5,-10.5,-45]; JN=['C9/C8','C8/C7','C7/C6','C6/C5','C5/C4','C4/C3','C3/C2','C2/skull']
out=[]; RES={}
def turn(neck): return np.diff(np.r_[np.asarray(neck,float)[:8]-NN,float(neck[8])+18.6])
def go(name,**p):
    o=body(p); rep(name,o); nk=p.get('neck',STAND); j=turn(nk); bad=[(k,round(v,1)) for k,v,u,d in zip(JN,j,UP,DN) if v>u+.05 or v<d-.05]; L=o['legs']
    print('    neck joints against neutral',np.round(j,1),'outside:',bad,'| mass centre ahead of toe bases',[round(float(o['cm'][0]-a['T'][0]),3) for a in L],'knee y',[round(float(a['K'][1]),3) for a in L]); out.append((name,o))
    RES[name]=dict(p={k:(np.asarray(v).round(2).tolist() if not np.isscalar(v) else v) for k,v in p.items()},neck_vs_neutral=np.round(j,1).tolist(),neck_vs_standing=np.round(j-turn(STAND),1).tolist(),cm=o['cm'].round(3).tolist(),snout=o['snout'].round(2).tolist(),eye=o['eye'].round(2).tolist(),chin=o['chin'].round(2).tolist(),head_yaw=round(float(o['head_yaw']),1),shoulder=o['shoulder'].round(2).tolist(),tail_tip=o['tail'][-1].round(2).tolist(),legs=[{k:round(float(a[k]),1) for k in ('thigh','shank','meta','knee_inside','ankle_inside')} for a in L],neck_base=o['neck'][0].round(3).tolist(),head_joint=o['neck'][-1].round(3).tolist()); return o
o=go('standing alert',hip=1.703,feet=[(.052,.19,0),(.052,-.19,0)],meta=[13,13]); I=inertia(o); print('mass',o['mass'],'inertia',np.round(I)); RES['standing alert']['inertia']=np.round(I).tolist()
tn=.7*NR+.5*NU; nk=np.append(NN+tn[:8]+6,8); ty=np.zeros(48); ty[:10]=.6
go('threat, jaws wide open',hip=1.69,pitch=6,feet=[(.18,.19,8),(-.10,-.18,8)],meta=[16,7],neck=nk,jaw=55,neck_yaw=12,tail_yaw=ty,tail_follow=.5)
dn=.95*ND; nk=np.append(NN+dn[:8]-23,-64)
go('feeding low',hip=1.56,pitch=-16,back_up=-7,feet=[(.16,.19,6),(-.03,-.18,6)],meta=[22,18],neck=nk,jaw=18,tail_follow=.55)
ty=np.zeros(48); ty[:14]=1.6; nk=np.append(NN+(.35*NR+.45*NU)[:8],-4)
go('looking back to the left',hip=1.70,feet=[(.09,.18,8),(-.03,-.17,4)],meta=[14,10],neck=nk,neck_yaw=95,back_yaw=10,tail_yaw=ty)
nk=np.append(NN+NR[:8],-14)
go('neck drawn back before the strike',hip=1.66,pitch=2,feet=[(.17,.18,6),(-.09,-.17,6)],meta=[18,8],neck=nk+2,jaw=35)
s=np.array(json.load(open(W0+'rest_tail.json')))
o=go('resting on the ground',hip=.665,pitch=12,feet=[(.62,.20,8),(.62,-.20,8)],meta=[84.5,84.5],zb=.06,neck=np.append(NN+(.3*NR)[:8]+12,-4),tail_slope=s,trunk_x=.483,tail_follow=0.)
c,sn=np.cos(12*R),np.sin(12*R); print('    boot',round(.665+.43*sn-.681*c,3),'seat bone',round(.665-.345*sn-.555*c,3),'thigh against pelvis',round(o['legs'][0]['thigh']-12,1))
low=[]
for i in range(1,49):
    q_=SK.station(float(SK.CV['Ca%d'%i][3][0])); m=(o['tail'][i-1]+o['tail'][i])/2; low.append(round(float(m[2]+(q_['bottom']-q_['line_z'])*np.cos(s[i-1]*R)),3))
print('    underside of the tail above the ground, Ca1 to Ca48',low)
draw(out,W0+'poses3.png',sc=106); json.dump(RES,open(W0+'poses3.json','w'),indent=0)
