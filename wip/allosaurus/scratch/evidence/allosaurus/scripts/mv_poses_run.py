import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from mv_pose import *
UP=[12,14.5,12,5.5,8.5,5,5,20]; DN=[-4.5,-7.5,-5.5,-13,-9.5,-10.5,-10.5,-45]
out=[]; RES={}
def turns(neck,frame):
    """per joint turn against the published neutral articulation; frame = slope of C9 in this pose minus 19.7"""
    s=np.asarray(neck,float); T=np.r_[s[:8]-NN,s[8]+18.6]; return np.diff(T)
def go(name,**p):
    o=body(p); rep(name,o); j=turns(p.get('neck',STAND),0)
    bad=[(k,round(v,1)) for k,v,u,d in zip(['C9/C8','C8/C7','C7/C6','C6/C5','C5/C4','C4/C3','C3/C2','C2/skull'],j,UP,DN) if v>u+.05 or v<d-.05]
    print('    neck joints against neutral',np.round(j,1),'outside:',bad)
    f=o['legs']; sole=[(L['T'][0]-.055,L['T'][0]+.36) for L in f]
    print('    mass centre ahead of toe bases',[round(float(o['cm'][0]-L['T'][0]),3) for L in f],'soles from',round(min(a for a,_ in sole),2),'to',round(max(b for _,b in sole),2))
    out.append((name,o)); s0=np.append(STAND[:8]-NN,STAND[8]+18.6); T=np.r_[np.asarray(p.get('neck',STAND))[:8]-NN,np.asarray(p.get('neck',STAND))[8]+18.6]
    RES[name]=dict(p={k:(np.asarray(v).round(2).tolist() if not np.isscalar(v) else v) for k,v in p.items()},neck_vs_neutral=np.round(j,1).tolist(),neck_vs_standing=np.round(np.diff(T)-np.diff(s0),1).tolist(),cm=o['cm'].round(3).tolist(),snout=o['snout'].round(2).tolist(),eye=o['eye'].round(2).tolist(),chin=o['chin'].round(2).tolist(),head_yaw=round(float(o['head_yaw']),1),shoulder=o['shoulder'].round(2).tolist(),tail_tip=o['tail'][-1].round(2).tolist(),legs=[{k:round(float(L[k]),1) for k in ('thigh','shank','meta','knee_inside','ankle_inside')} for L in f],neck_base=o['neck'][0].round(3).tolist(),head_joint=o['neck'][-1].round(3).tolist())
    return o
base=dict(hip=1.635,feet=[(.065,.13,5),(.065,-.13,5)],meta=[13,13])
o=go('standing alert',**base); I=inertia(o); print('mass',o['mass'],'inertia',np.round(I)); RES['standing alert']['inertia']=np.round(I).tolist()
turn=.7*NR+.5*NU; nk=np.append(NN+turn[:8]+6,8); ty=np.zeros(50); ty[:10]=.6
go('threat, jaws wide open',hip=1.63,pitch=6,feet=[(.26,.16,8),(-.03,-.15,8)],meta=[17,6],neck=nk,jaw=65,neck_yaw=12,tail_yaw=ty,tail_follow=.5)
dn=.95*ND; nk=np.append(NN+dn[:8]-23,-66)
go('feeding low',hip=1.47,pitch=-16,back_up=-7,feet=[(.30,.17,6),(.10,-.15,6)],meta=[24,20],neck=nk,jaw=22,tail_follow=.55)
ty=np.zeros(50); ty[:14]=1.6; nk=np.append(NN+(.35*NR+.45*NU)[:8],-4)
go('looking back to the left',hip=1.625,feet=[(.13,.15,8),(.0,-.14,4)],meta=[14,10],neck=nk,neck_yaw=95,back_yaw=10,tail_yaw=ty)
nk=np.append(NN+(1.0*NR)[:8],-14)
go('neck drawn back before the strike',hip=1.59,pitch=2,feet=[(.24,.14,6),(-.02,-.14,6)],meta=[19,9],neck=nk+2,jaw=35)
s=np.r_[np.linspace(-6,-22,10),np.full(6,-22),np.linspace(-18,0,8),np.zeros(26)]
go('resting on the ground',hip=.70,feet=[(.598,.20,8),(.598,-.20,8)],meta=[88,88],zb=.055,neck=np.append(NN+(.6*NR+.3*NU)[:8],-4),tail_slope=s)
draw(out,W0+'poses.png',sc=112); json.dump(RES,open(W0+'poses.json','w'),indent=0)
