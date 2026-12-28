import numpy as np, sys, itertools
sys.path.insert(0,__file__.rsplit('/',1)[0])
from flesh import *
from scipy.spatial import ConvexHull
N=16
def ring(x,n=N,ex=2.0,scale=1.0,shift=None):
    hw,lo,wi,hi=axial_params(x)
    a=2*np.pi*np.arange(n)/n; c=(lo+hi)/2; h=(hi-lo)/2
    return np.c_[np.full(n,x),hw*np.cos(a)*scale,c+h*np.sin(a)*scale]
def hull_out(rings):
    P=np.vstack(rings); H=ConvexHull(P)
    # sample the hull's cross-sections
    x0,x1=P[:,0].min(),P[:,0].max(); worst=(0,0)
    for x in np.linspace(x0,x1,41)[1:-1]:
        pts=[]
        for s in H.simplices:
            for i,j in ((0,1),(1,2),(2,0)):
                p,q=P[s[i]],P[s[j]]
                if (p[0]-x)*(q[0]-x)<0: t=(x-p[0])/(q[0]-p[0]); pts.append(p+t*(q-p))
        if len(pts)<3: continue
        pts=np.array(pts); o=axial_out2(np.c_[np.full(len(pts),x),pts[:,1:]]).max()
        if o>worst[0]: worst=(o,x)
    return H.volume,worst
def report(name,cuts,mass):
    V=0; w=[]
    for piece in cuts:
        v,o=hull_out([ring(x) for x in piece]); V+=v; w.append(f'{piece[0]:.2f}..{piece[-1]:.2f}: out {o[0]*1000:.0f} mm at {o[1]:.2f}')
    print(f'{name}: V {V:.4f} -> {mass/V:.0f} kg/m3 | '+' | '.join(w))
if __name__=='__main__':
    report('trunk 2',[(-.29,0,.28,.4),(.4,.64,1.0,1.24,1.497)],508.6)
    report('trunk 2b',[(-.29,-.14,0,.28,.4),(.4,.52,.76,1.0,1.24)],508.6)
    report('trunk 3',[(-.29,0,.28,.4),(.4,.64,.88,1.12),(1.12,1.33,1.497)],508.6)
    for t in ([(-.29,-.64),(-.64,-1.1),(-1.1,-1.787)],[(-.29,-.64),(-.64,-.95),(-.95,-1.25),(-1.25,-1.787)],[(-.29,-.52),(-.52,-.8),(-.8,-1.1),(-1.1,-1.787)],[(-.29,-.95),(-.95,-1.787)]):
        report('tail base',t,259.6)
    for t in ([(-1.787,-2.6),(-2.6,-4.929)],[(-1.787,-2.6),(-2.6,-4.88)],[(-1.787,-2.25,-2.95),(-2.95,-4.0,-4.8,-4.929)],[(-1.787,-2.95),(-2.95,-4.8)],[(-1.787,-2.25,-2.6,-2.95),(-2.95,-3.65,-4.929)],[(-1.787,-2.25,-2.6,-2.95,-4.0,-4.929)]):
        report('tail distal',t,96.8)
    report('neck',[(1.497,1.6,1.76,1.92,2.07),(2.07,2.14,2.21)],85.4)
    report('neck 1',[(1.497,1.6,1.76,1.92,2.07,2.21)],85.4)
