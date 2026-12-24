"""Joint centres of the limbs of NHMUK R36730 from the scan: circle through the rolling edge of each joint end seen along its hinge; ball fit for the thigh head (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from mv_limb_joints_lib import *
def arc(q,direction,half,depth):
    """points of the convex outline of q (2-D) whose outward normal lies within 'half' degrees of 'direction' (deg, 0 = +u, 90 = +h)"""
    h=q[ConvexHull(q).vertices]; n=len(h); c=h.mean(0); out=[]
    for i in range(n):
        p0,p1=h[i],h[(i+1)%n]; e=p1-p0; L=np.linalg.norm(e); nn=np.array([e[1],-e[0]])/max(L,1e-9)
        if nn@((p0+p1)/2-c)<0: nn=-nn
        ang=np.degrees(np.arctan2(nn[1],nn[0])); dd=(ang-direction+180)%360-180
        if abs(dd)<=half: out.append(p0+e*np.linspace(0,1,max(2,int(L/.0015)))[:,None])
    return np.concatenate(out)
def fit3(P):
    """circle, radius limited"""
    f=lambda x: np.hypot(P[:,0]-x[0],P[:,1]-x[1])-x[2]; best=None
    for r0 in(.03,.045,.06):
        r=least_squares(f,[P[:,0].mean(),P[:,1].mean()+r0*(1 if P[:,1].mean()<0 else -1),r0],loss='soft_l1',f_scale=.003,bounds=([-3,-3,.015],[3,3,.10]))
        if best is None or r.cost<best.cost: best=r
    return best.x,float(np.sqrt(np.mean(f(best.x)**2)))
up=np.array([0,0,1.]); X=np.array([1.,0,0]); panels=[]; J={}
def joint(name,r,upv,end,direction,half,depth,frac_axis=.10,b=None):
    p=A[R==r]; o,a=long_axis(p,upv); q=endpts(p,a,end,frac_axis); 
    if b is None: _,b=widest(q,a)
    f=np.cross(b,a); f=f if f@X>0 else -f; h=(p-o)@a; m=(h<h.min()+depth) if end=='low' else (h>h.max()-depth)
    Q=np.stack([(p-o)@f,(p-o)@a],1); P=arc(Q[m],direction,half,depth); (cx,cy,rr),rms=fit3(P)
    w=(q-o)@b; mid=(np.percentile(w,1)+np.percentile(w,99))/2; C=o+f*cx+a*cy+b*mid
    J[name]=dict(centre=C.tolist(),r=float(rr),rms=rms,axis=b.tolist(),long=a.tolist(),front=f.tolist(),width=float(np.ptp(np.percentile(w,[1,99]))))
    panels.append(picture(Q,[(cx,cy,rr,(220,0,0))],name)); I=panels[-1]
    print(f'{name:14s} centre {C.round(3)} r {1000*rr:.0f} mm rms {1000*rms:.1f} mm; end is {1000*abs((h.min() if end=="low" else h.max())-cy):.0f} mm beyond the centre along the bone; width {1000*J[name]["width"]:.0f}')
    return C
for s,rf,rt,rh,ru,rr_ in(('R',5,6,19,43,59),('L',27,20,21,66,80)):
    hu=np.array([.7,0,.7]) if s=='R' else up
    joint('knee '+s+' (thigh)',rf,up,'low',-90,65,.07); joint('ankle '+s,rt,up,'low',-90,65,.055); joint('knee '+s+' (shank top)',rt,up,'high',90,60,.05)
    joint('elbow '+s,rh,hu,'low',-90,65,.07); 
    # head of the upper arm: back-upward part of the outline seen along the elbow axis
    joint('shoulder '+s,rh,hu,'high',120,50,.10,b=np.array(J['elbow '+s]['axis']))
    # thigh head: ball through the inner, upper part
    p=A[R==rf]; o,a=long_axis(p,up); h=(p-o)@a; q=endpts(p,a,'high',.12); _,b=widest(q,a); inner=-1 if s=='L' else 1   # inner side = toward the midline; +b is left
    w=(p-o)@b*inner; m=(h>h.max()-.085)&(w>np.percentile(w[h>h.max()-.085],99.5)-.085); (c0,c1,c2,rr),rms=sphere(p[m],.05); J['hip '+s]=dict(centre=[c0,c1,c2],r=float(rr),rms=rms); print(f'hip {s}          centre {np.round([c0,c1,c2],3)} r {1000*rr:.0f} rms {1000*rms:.1f} n {m.sum()} top of bone {1000*(h.max()-(np.array([c0,c1,c2])-o)@a):.0f} mm above centre, inner edge {1000*(w.max()-(np.array([c0,c1,c2])-o)@b*inner):.0f} mm')
    f=np.cross(b,a); C=np.array([c0,c1,c2]); panels.append(picture(np.stack([(p-o)@b,(p-o)@a],1),[((C-o)@b,(C-o)@a,rr,(0,0,220))],'hip '+s+' front'))
d=lambda a,b: np.linalg.norm(np.array(J[a]['centre'])-np.array(J[b]['centre']))
for s in 'RL':
    print(s,'hip-knee %.0f'%(1000*d('hip '+s,'knee '+s+' (thigh)')),'knee-ankle in the mount %.0f'%(1000*d('knee '+s+' (thigh)','ankle '+s)),'shoulder-elbow %.0f'%(1000*d('shoulder '+s,'elbow '+s)))
json.dump(J,open(M.OUT+'limb_fit.json','w'),indent=0); sheet(panels,M.OUT+'limb_fit.png',6)
