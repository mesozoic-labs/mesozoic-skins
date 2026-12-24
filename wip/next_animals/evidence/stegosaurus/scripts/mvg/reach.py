"""How far can a leg reach in front of and behind its upper joint while the foot stands? (own code)
Sagittal plane, metres, degrees. Reference point of a foot = joint at the base of the middle toe/finger."""
import numpy as np
from math import *
def two(l1,l2,dx,dz,bend):
    """upper joint at 0,0; lower joint at dx,dz (dz<0). bend=+1 middle joint ahead (knee), -1 behind (elbow).
    returns angle of upper bone from straight down (forward +), of lower bone, interior angle; None if out of reach"""
    r=hypot(dx,dz)
    if r>l1+l2-1e-9 or r<abs(l1-l2): return None
    a=atan2(dx,-dz); c=(l1*l1+r*r-l2*l2)/(2*l1*r); b=acos(max(-1,min(1,c)))
    t1=a+bend*b; kx=l1*sin(t1); kz=-l1*cos(t1); t2=atan2(dx-kx,-(dz-kz)); inn=acos((l1*l1+l2*l2-r*r)/(2*l1*l2))
    return degrees(t1),degrees(t2),degrees(inn)
HIND=dict(l1=.767,l2=.520,ank=(-.055,.130),ref=.075,bend=1,maxin=172.)   # ankle behind and above the toe joint; height of toe joint
FORE=dict(l1=.355,l2=.3845,ank=(-.025,.115),ref=.045,bend=-1,maxin=168.) # wrist above finger joint
def place(L,phi):
    """wrist/ankle position relative to the reference joint, foot turned by phi (heel up +), radians"""
    x,z=L['ank']; return (x*cos(phi)+z*sin(phi), -x*sin(phi)+z*cos(phi))
def reach(L,h,phimax,t1max=None,phimin=-10.):
    """largest forward / backward distance of the ref joint from the hip/shoulder with the upper joint at height h"""
    best=[None,None]
    for x in np.arange(0,.9,.005):
        for sgn,i in((1,0),(-1,1)):
            ok=False
            for phi in np.radians(np.arange(phimin,phimax+.1,2.5)):
                if sgn>0 and phi>radians(1): continue
                if sgn<0 and phi<0: continue
                ax,az=place(L,phi); q=two(L['l1'],L['l2'],sgn*x+ax,az+L['ref']-h,L['bend'])
                if q and q[2]<=L['maxin'] and (t1max is None or q[0]<=t1max): ok=True;break
            if ok: best[i]=x
    return best
if __name__=='__main__':
    print('hind: height, ahead, behind (heel up to 45)')
    for h in(1.40,1.42,1.44,1.46,1.48): print(h,reach(HIND,h,45))
    for t in(None,20,10,0):
        print('fore, upper arm at most',t,'deg ahead of vertical')
        for h in(.76,.78,.80,.82,.84,.86): print(h,reach(FORE,h,45,t))
