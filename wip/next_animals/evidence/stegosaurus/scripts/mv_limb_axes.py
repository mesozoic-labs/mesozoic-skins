"""Look at the ends of femur, tibia, humerus from three sides with their widest direction (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from mv_limb_joints_lib import *
up=np.array([0,0,1.]); X=np.array([1.,0,0]); panels=[]
for r,n,u in [(5,'femur R',up),(27,'femur L',up),(6,'tibia R',up),(20,'tibia L',up),(19,'humerus R',np.array([.7,0,.7])),(21,'humerus L',up)]:
    p=A[R==r]; o,a=long_axis(p,u); h=(p-o)@a; L=np.ptp(h)
    for end in('low','high'):
        q=endpts(p,a,end,.10); w,b=widest(q,a); f=np.cross(b,a); f=f if f@X>0 else -f
        print(f'{n:10s} {end:4s} axis {a.round(3)} length {1000*L:.0f} end width {1000*w:.0f} along b {b.round(3)} depth {1000*(np.percentile(q@f,99)-np.percentile(q@f,1)):.0f} along f {f.round(3)}')
        if end=='low':
            Q=np.stack([(p-o)@f,(p-o)@a],1); panels.append(picture(Q,[],n+' side (low end)')); Q=np.stack([(p-o)@b,(p-o)@a],1); panels.append(picture(Q,[],n+' front'))
sheet(panels,M.OUT+'limb_axes.png',6)
