"""Fit the right ilium outline of Fig 31A (photo from below, bar 10 cm) to the scan seen from below: similarity transform by ICP."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from sk_common import *; from sk_render import *
from skimage import measure, morphology; from scipy.spatial import cKDTree
im=np.array(Image.open(E+'papers/maidment2015/figs/g031.png').convert('RGB')).astype(float); print(im.shape)
k=im.shape[1]/2056.; A=im[:int(870*k),:int(880*k)]
g=A.min(2); m=(A.sum(2)<560); m=morphology.binary_closing(m,morphology.disk(5)); m=morphology.remove_small_objects(m,20000); m=morphology.remove_small_holes(m,3000)
lab=measure.label(m); 
for p in measure.regionprops(lab): print('region',p.label,p.area,p.bbox)
# bar
bar=(im.max(2)<25)[int(25*k):int(65*k),int(420*k):int(550*k)]; bx=np.where(bar.mean(0)>0.3)[0]; barpx=bx.max()-bx.min()+1; print('bar px',barpx)
big=max(measure.regionprops(lab),key=lambda p:p.area).label; M=lab==big
c=max(measure.find_contours(M.astype(float),0.5),key=len)[:,::-1]            # x,y image px
mm=100./barpx; Pm=np.c_[c[:,0]*mm,-c[:,1]*mm]; Pm=Pm[::4]
# use only the free edge of the ilium (image x left of the sacrum: x<470*k) and not the thin rib
use=c[::4,0]<470*k; Pm=Pm[use]; print('photo points',len(Pm))
z=np.load(OUT+'straight0.npz'); V,F,vr,fr=z['V'],z['F'],z['vr'],z['fr']
f=F[fr==0]; b=(-700,300,-450,650); im2,inf=render(V,f,(0,1,0),(1,0,0),1.0,box=b,colors=np.full((len(f),3),200)); S=(np.asarray(im2).sum(2)<760) if np.asarray(im2).ndim==3 else np.asarray(im2)<250
S=morphology.binary_closing(S,morphology.disk(2)); cs=max(measure.find_contours(S.astype(float),0.5),key=len)[:,::-1]; Ps=np.c_[cs[:,0]+b[0],b[3]-cs[:,1]]; T=cKDTree(Ps)
best=None
for a0 in range(-40,41,10):
    a=np.radians(a0); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); s=1.; q=Pm-Pm.mean(0); tgt=Ps[Ps[:,0]<-200]; t=tgt.mean(0)
    Q=s*q@R.T+t; w=np.ones(len(Q),bool)
    for it in range(200):
        d,i=T.query(Q); w=d<max(np.quantile(d,.85),3); X=q[w]; Y=Ps[i[w]]; mx,my=X.mean(0),Y.mean(0); H=(X-mx).T@(Y-my); U,D,Vt=np.linalg.svd(H); R=Vt.T@np.diag([1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T; s=D@[1,np.sign(np.linalg.det(Vt.T@U.T))]/((X-mx)**2).sum(); t=my-s*R@mx; Q=s*q@R.T+t
    d,_=T.query(Q); e=np.sqrt((d[w]**2).mean())
    if best is None or e<best[0]: best=(e,a0,s,np.degrees(np.arctan2(R[1,0],R[0,0])),Q,w)
print('rms %.1f mm start %d scale scan/photo %.4f turn %.1f deg used %.0f%%'%(best[0],best[1],best[2],best[3],100*best[5].mean()))
I=Image.fromarray(np.asarray(im2).astype(np.uint8)).convert('RGB'); d=ImageDraw.Draw(I)
for (x,y),w in zip(best[4],best[5]): d.ellipse([x-b[0]-1.5,b[3]-y-1.5,x-b[0]+1.5,b[3]-y+1.5],fill=(255,0,0) if w else (0,0,255))
I.save(OUT+'ilium_fit.png'); print(I.size)
