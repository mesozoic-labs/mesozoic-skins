"""Joint centres of the limbs in the scan (NHMUK R36730): circles fitted to the joint ends seen along the hinge axis (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from scipy.spatial import ConvexHull; from scipy.optimize import least_squares
import mv_render as M
from PIL import Image,ImageDraw,ImageFont
A,R=M.A,M.R; F=ImageFont.load_default(size=13)
def frame(p,prox,front):
    """a: long axis toward 'prox' point; b: widest cross axis, pointing to the animal's left; c = front-ish = b x a"""
    o=p.mean(0); w,e=np.linalg.eigh(np.cov((p-o).T)); a=e[:,2]; 
    if (prox-o)@a<0: a=-a
    b=e[:,1]; 
    if b[1]<0: b=-b
    c=np.cross(b,a); 
    if c@front<0: c=-c
    return o,a,b,c
def hull2(q):
    h=q[ConvexHull(q).vertices]
    # dense points along the hull
    out=[]; n=len(h)
    for i in range(n):
        d=np.linalg.norm(h[(i+1)%n]-h[i]); k=max(1,int(d/0.002)); out.append(h[i]+(h[(i+1)%n]-h[i])*np.linspace(0,1,k,endpoint=False)[:,None])
    return np.concatenate(out)
def fitcircle(P):
    f=lambda x: np.hypot(P[:,0]-x[0],P[:,1]-x[1])-x[2]
    r=least_squares(f,[P[:,0].mean(),P[:,1].mean(),0.05],loss='soft_l1',f_scale=0.004); return r.x,np.sqrt(np.mean(np.minimum(np.abs(f(r.x)),0.02)**2))
def endfit(q2,end,depth,sel=None):
    """q2: (c,a) coordinates of an end, circle through the convex outline of the last 'depth' metres"""
    a=q2[:,1]; lim=a.min()+depth if end=='low' else a.max()-depth
    m=a<lim if end=='low' else a>lim
    h=hull2(q2[m]); 
    k=(h[:,1]<lim-0.004) if end=='low' else (h[:,1]>lim+0.004)
    h=h[k]; return fitcircle(h)[0],h
def view(q,title,marks,res=900):
    lo,hi=q.min(0)-.03,q.max(0)+.03; W,H=((hi-lo)*res).astype(int); I=np.full((H,W,3),255,np.uint8)
    x=((q[:,0]-lo[0])*res).astype(int); y=((hi[1]-q[:,1])*res).astype(int); I[y,x]=(150,140,120); I=Image.fromarray(I); d=ImageDraw.Draw(I)
    for cx,cy,r,col in marks:
        X,Y=(cx-lo[0])*res,(hi[1]-cy)*res; d.ellipse([X-r*res,Y-r*res,X+r*res,Y+r*res],outline=col,width=2); d.line([X-6,Y,X+6,Y],fill=col,width=2); d.line([X,Y-6,X,Y+6],fill=col,width=2)
    d.text((4,H-16),title,fill=(200,0,0),font=F); return I
X=np.array([1.,0,0]); Z=np.array([0,0,1.])
panels=[]; out={}
def bone(r,name,prox,front,depth_lo,depth_hi,axis=None):
    p=A[R==r]; o,a,b,c=frame(p,prox,front)
    if axis is not None:
        b=axis-(axis@a)*a; b/=np.linalg.norm(b); c=np.cross(b,a); c=c if c@front>0 else -c
    q=np.stack([(p-o)@c,(p-o)@a],1); (lx,ly,lr),_=endfit(q,'low',depth_lo); (hx,hy,hr),_=endfit(q,'high',depth_hi)
    panels.append(view(q,name+' seen along the hinge',[(lx,ly,lr,(220,0,0)),(hx,hy,hr,(0,0,220))]))
    w=(p-o)@b
    def back(x,y,end):
        aa=q[:,1]; m=(aa<aa.min()+0.06) if end=='low' else (aa>aa.max()-0.06); mid=(np.percentile(w[m],3)+np.percentile(w[m],97))/2
        return o+c*x+a*y+b*mid
    L=np.ptp(q[:,1]); C1,C0=back(hx,hy,'high'),back(lx,ly,'low')
    out[name]=dict(rank=r,length_axis=float(L),upper=C1.tolist(),upper_r=float(hr),lower=C0.tolist(),lower_r=float(lr),a=a.tolist(),b=b.tolist(),c=c.tolist())
    print(f'{name:9s} length along axis {1000*L:.0f}  upper centre {C1.round(3)} r {1000*hr:.0f}  lower centre {C0.round(3)} r {1000*lr:.0f}  centre-to-centre {1000*np.linalg.norm(C1-C0):.0f}  long axis lean fore-aft {np.degrees(np.arctan2(a@X,a@Z)):+.0f} deg (top forward +), sideways {np.degrees(np.arctan2(a[1],a[2])):+.0f}')
    return o,a,b,c
up=np.array([0,0,5.])
bone(5,'femur R',A[R==5].mean(0)+up,X,0.09,0.09); bone(27,'femur L',A[R==27].mean(0)+up,X,0.09,0.09)
bone(6,'tibia R',A[R==6].mean(0)+up,X,0.07,0.05); bone(20,'tibia L',A[R==20].mean(0)+up,X,0.07,0.05)
bone(19,'humerus R',A[R==19].mean(0)+up+X*3,X,0.08,0.07); bone(21,'humerus L',A[R==21].mean(0)+up,X,0.08,0.07)
bone(43,'ulna R',A[R==43].mean(0)-X*5+up*.2,X,0.05,0.05); bone(66,'ulna L',A[R==66].mean(0)+up,X,0.05,0.05)
bone(59,'radius R',A[R==59].mean(0)-X*5+up*.2,X,0.05,0.04); bone(80,'radius L',A[R==80].mean(0)+up,X,0.05,0.04)
json.dump(out,open(M.OUT+'limb_joints.json','w'),indent=0)
W=sum(i.size[0] for i in panels)+8*len(panels); H=max(i.size[1] for i in panels); S=Image.new('RGB',(W,H),'white'); x=0
for i in panels: S.paste(i,(x,H-i.size[1])); x+=i.size[0]+8
S.save(M.OUT+'limb_joints.png'); print(S.size)
