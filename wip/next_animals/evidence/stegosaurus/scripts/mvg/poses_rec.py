"""The named poses and limits again, drawn with the recommended skeleton (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec
from poses import *
import rig
def rp(n,p): print(n,{k:np.round(v,2).tolist() for k,v in p.items() if k in('beak','eye','tail_tip','spike_L1','spike_R1','spike_L2','spike_R2','shoulderL')})
nk=lambda a,b:{**{k:a for k in REAR},**{k:b for k in FRONT}}
out=sys.argv[1]
if out=='a':
    X,p=pose(); rp('standing',p); draw(X,'right',(-3.,3.,-.05,2.65),230,W+'rec_stand.png',marks=p)
    s,q=foreleg(3); L={k:dict(upper=q[0],lower=q[1]) for k in('LF','RF')}
    X,p=pose(nup=nk(-6,-3),skull_up=15,jaw=12,pitch=3,tup=tab([(2,7,-.5)]),limb=L); rp('feeding',p); draw(X,'right',(-3.,3.,-.05,2.65),230,FG+'computed_pose_feeding_low.png',marks=p,text='feeding low')
    X,p=pose(nup=nk(1,3),skull_up=10); rp('head high',p); draw(X,'right',(-3.,3.,-.05,2.65),230,FG+'computed_pose_head_high.png',marks=p,text='head high')
    X,p=pose(nleft={k:6 for k in ALL},skull_left=15); rp('neck limit',p); draw(X,'top',(-3.,3.,-1.3,1.3),230,FG+'computed_neck_limit_left_top.png',marks=p,text='neck 6 deg per joint to the left, skull 15')
    for f,nm in((.7,'strike'),(1.,'limit')):
        tl={k:f*v for k,v in LEFT.items()}; tu=tab([(2,14,1.5),(15,46,.7)]) if nm=='strike' else {}
        s,q=foreleg(1.5,wx=1.22,out=12); L={k:dict(upper=q[0],lower=q[1],out=12) for k in('LF','RF')} if nm=='strike' else None
        X,p=pose(tup=tu,tleft=tl,nleft={k:5 for k in ALL} if nm=='strike' else {},skull_left=15 if nm=='strike' else 0,nup={k:.8 for k in FRONT} if nm=='strike' else {},pitch=1.5 if nm=='strike' else 0,limb=L); rp(nm,p)
        if nm=='strike': draw(X,'top',(-3.,3.,-1.6,2.2),230,FG+'computed_pose_tail_strike_top.png',marks=p,text='tail raised to strike, from above'); draw(X,'left',(-3.,3.,-.05,2.9),230,FG+'computed_pose_tail_strike_left.png',marks=p,text='tail raised to strike, from the left')
        else: draw(X,'top',(-3.,3.,-1.6,2.2),230,FG+'computed_tail_limit_left_top.png',marks=p,text='tail at its limit to the left, from above')
else:
    from rear import com
    pit,th,sh=45,35,-15; c,an=com(pit,th,sh); L={k:dict(upper=th,lower=sh) for k in('LH','RH')}; L.update({k:dict(upper=-10,lower=60,end=30) for k in('LF','RF')})
    X,p=pose(pitch=-pit,tup=tab([(2,46,2.5)]),limb=L); dz=.205-p['ankleL'][2]; X[:,2]+=dz; pp={k:v+[0,0,dz] for k,v in p.items()}; q=dict(beak=pp['beak'],ankleL=pp['ankleL'],com=np.array([c[0],0,1.48+dz+c[1]])); rp('rearing',pp); draw(X,'right',(-3.,2.4,-.1,3.6),200,FG+'computed_rearing_45deg_not_recommended.png',marks=q,text='rearing, a hypothesis; circle in the trunk = centre of mass')
