"""How far does every bone lie inside the recommended skin? (mm; negative = bone sticks out)"""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
from sk_lib import E
def check(hw,skip=('plate','spike','femur','shin','foot','humerus','forearm','hand','scapula','skull','jaw'),verbose=True):
    """hw(x,z) -> half width of the skin (0 above the top / below the bottom)"""
    z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'],z['f'],z['bone'],[str(q) for q in z['names']]
    out={}
    for i,nm in enumerate(n):
        if nm.startswith(skip): continue
        P=v[np.unique(f[b==i])].astype(float); w=hw(P[:,0],P[:,2]); d=(w-np.abs(P[:,1]))*1000
        k=d.argmin(); out[nm]=(d.min(),float((d<0).mean()),P[k])
    if verbose:
        for nm,(m,fr,p) in sorted(out.items(),key=lambda q:q[1][0]):
            if m<14: print('%-18s least %6.0f mm  share outside %.2f  at x %.2f |y| %.3f z %.3f'%(nm,m,fr,p[0],abs(p[1]),p[2]))
    return out
if __name__=='__main__':
    from sk_body import ST
    A=np.array(ST)
    def hw(x,z):
        t,b,w,z0,a,c=[np.interp(x,A[:,0],A[:,k]) for k in range(1,7)]
        q=np.where(z>=z0,(z-z0)/(t-z0),(z0-z)/(z0-b)); n=np.where(z>=z0,a,c); r=np.where(q<1,w*(1-np.clip(q,0,1)**n)**(1/n),-(q-1)*.3); return r
    check(hw)
