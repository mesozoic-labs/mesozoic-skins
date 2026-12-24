"""Named standing poses with the recommended limits, drawn with the real bones (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
from rig import *
from gait import two
# joints named by the vertebra IN FRONT of the joint: CV13 = joint D1/C13 ... C1 = joint axis/atlas. 13 neck joints (the joint D2/D1 belongs to the trunk)
REAR=['CV13','CV12','CV11','CV10','CV9','CV8']; FRONT=['CV7','CV6','CV5','CV4','CV3','C2','C1']; ALL=REAR+FRONT
assert len(ALL)==13
def tab(d): return {('CD%d'%k):v for a,b,v in d for k in range(a,b+1)}
def foreleg(pitch,rise=0.,wx=1.19,wz=.175,out=0.):
    a=np.radians(pitch); s=Ry(a)@np.array([1.34,0,-.638])+HP+[0,0,rise]; c=np.cos(np.radians(out)); q=two(.355,.3845,wx-s[0],(wz-s[2])/c,-1); return s,q
def report(name,p,extra=''):
    print('==',name,extra); print('  ',{k:np.round(v,2).tolist() for k,v in p.items() if k in('beak','eye','head','tail_tip','spike_L1','spike_R1','spike_L2','spike_R2','shoulderL','elbowL')})
LEFT=tab([(2,6,2.5),(7,20,4),(21,35,5),(36,46,4)])
if __name__=='__main__':
    # 1 feeding low
    for pitch,(r_,f_,sk) in((3,(6,2,-15)),(3,(6,3,-15)),(3,(7,2,-10)),(4,(6,2.5,-15)),(5,(6,2,-15)),(0,(6,2,-15)),(0,(6,3,0)),(0,(6,4,25)),(5,(6,4,25))):
        s,q=foreleg(pitch); L={k:dict(upper=q[0],lower=q[1]) for k in('LF','RF')}
        nup={**{k:-r_ for k in REAR},**{k:-f_ for k in FRONT}}
        X,p=pose(nup=nup,skull_up=-sk,jaw=12,pitch=pitch,tup=tab([(2,7,-.5)]),limb=L); d=p['beak']-p['head']
        report('feeding low',p,'pitch %g rear %g front %g skull %g: shoulder %.3f, upper arm %.1f forearm %.1f elbow inside %.1f, head axis %.0f below level, sum of neck bend %g'%(pitch,r_,f_,sk,s[2],*q,np.degrees(np.arctan2(-d[2],d[0])),6*r_+7*f_))
        if pitch==3 and r_==6 and f_==3: draw(X,'right',(-3.,3.,-.05,2.65),230,W+'pose_feed.png',marks=p,text='feeding low')
    # 2 strike
    for f in(.7,1.):
        tl={k:f*v for k,v in LEFT.items()}; tu=tab([(2,14,1.5),(15,19,.7),(20,46,.7)])
        s,q=foreleg(1.5,wx=1.22,out=12); L={k:dict(upper=q[0],lower=q[1],out=12) for k in('LF','RF')}
        X,p=pose(tup=tu,tleft=tl,nleft={k:5 for k in ALL},skull_left=15,nup={k:.8 for k in FRONT},pitch=1.5,limb=L)
        report('strike %.1f'%f,p,'sum tail %g left, %g up; shoulder %.3f, upper arm %.1f forearm %.1f elbow %.1f'%(sum(tl.values()),sum(tu.values()),s[2],*q))
        draw(X,'top',(-3.,3.,-1.6,2.2),230,W+'pose_strike_top_%d.png'%(10*f),marks=p,text='tail bent to the left, from above'); draw(X,'left',(-3.,3.,-.05,2.9),230,W+'pose_strike_left_%d.png'%(10*f),marks=p,text='tail bent to the left, from the left')
    # 3 head high
    for a,b,sk in((3,1,10),(3,1,0),(2,.5,5),(3,1,15),(4,2,15)):
        nup={**{k:b for k in REAR},**{k:a for k in FRONT}}; X,p=pose(nup=nup,skull_up=sk); d=p['beak']-p['head']; report('head high',p,'front %g rear %g skull %g; head axis %.0f below level'%(a,b,sk,np.degrees(np.arctan2(-d[2],d[0]))))
        if a==3 and sk==10: draw(X,'right',(-3.,3.,-.05,2.65),230,W+'pose_high.png',marks=p,text='head high')
    # neck to the side
    for w_ in(4,7,8.5): X,p=pose(nleft={k:w_ for k in ALL}); report('neck left %g per joint = %g'%(w_,13*w_),p)
    X,p=pose(nleft={k:6 for k in ALL},skull_left=15); report('neck left 6 per joint + skull 15 (sum 78+15)',p); draw(X,'top',(-3.,3.,-1.3,1.3),230,W+'pose_neck_left.png',marks=p)
    # 4 rearing
    for pit,th,sh,tu in((-45,35,-40,tab([(2,46,2.5)])),(-35,30,-35,tab([(2,46,2.)]))):
        L={k:dict(upper=th,lower=sh) for k in('LH','RH')}; L.update({k:dict(upper=-10,lower=60,end=30) for k in('LF','RF')})
        X,p=pose(pitch=pit,tup=tu,limb=L); an=p['ankleL']; report('rearing',p,'body %g, ankle x %.2f z %.2f'%(-pit,an[0],an[2])); dz=.205-an[2]; X[:,2]+=dz; print('   hip height',1.48+dz,'tail lowest',X[(PT=='axial')&(X[:,0]<-1)][:,2].min(),'beak height',p['beak'][2]+dz,'toe x',an[0]+.1,'heel x',an[0]-.06); draw(X,'right',(-3.,2.4,-.6,4.0),200,W+'pose_rear_%d.png'%(-pit),text='rearing')
