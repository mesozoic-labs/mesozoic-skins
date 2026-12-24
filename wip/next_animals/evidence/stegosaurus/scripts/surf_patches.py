# three patches of the recommended skin at true scale, to check the pattern by eye: upper flank, side of the neck, elbow
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; k=5.; rng=np.random.default_rng(3)
def patch(w,h,ground,large,ring,relief,order,groove=.65):
    W,H=int(w*k),int(h*k); y,x=np.mgrid[0:H,0:W]/k; G=np.c_[x.ravel(),y.ravel()]
    # ground scales: jittered six-sided lattice turned by 47 degrees, less order = more jitter; then two rounds of relaxing
    d=ground; a=np.arange(-w-h,w+h,d); rows=np.arange(-w-h,w+h,d*.866); P=np.concatenate([np.c_[a+(i%2)*d/2,np.full(len(a),r)] for i,r in enumerate(rows)]); c,s=np.cos(np.radians(47)),np.sin(np.radians(47)); P=P@np.array([[c,s],[-s,c]])+[w/2,h/2]; P+=rng.normal(0,d*order,P.shape); P=P[(P[:,0]>-3*d)&(P[:,0]<w+3*d)&(P[:,1]>-3*d)&(P[:,1]<h+3*d)]
    big=[]
    for (px,py,a_,b_,an) in large: big.append((px,py,a_/2,b_/2,np.radians(an)))
    keep=np.ones(len(P),bool); add=[]
    def ell(Q,e,m=0.): dx,dy=Q[:,0]-e[0],Q[:,1]-e[1]; ca,sa=np.cos(e[4]),np.sin(e[4]); u,v=dx*ca+dy*sa,-dx*sa+dy*ca; return np.hypot(u/(e[2]+m),v/(e[3]+m))
    for e in big:
        keep&=ell(P,e,ground*(1.02 if ring else .42))>1; t=np.linspace(0,2*np.pi,400); X=np.c_[(e[2]+ground*.52)*np.cos(t),(e[3]+ground*.52)*np.sin(t)]; s_=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))]; n=max(9,int(round(s_[-1]/(ground*1.12)))) if ring else 0
        if n: q=np.arange(n)*s_[-1]/n; R=np.c_[np.interp(q,s_,X[:,0]),np.interp(q,s_,X[:,1])]; ca,sa=np.cos(e[4]),np.sin(e[4]); add.append(np.c_[R[:,0]*ca-R[:,1]*sa+e[0],R[:,0]*sa+R[:,1]*ca+e[1]])
    P=np.concatenate([P[keep]]+add) if add else P[keep]
    bm=np.zeros(H*W); 
    for e in big: bm=np.maximum(bm,np.clip((1-ell(G,e))/.0001,0,1))
    for _ in range(2):
        l=cKDTree(P).query(G,workers=1)[1]; l[bm>0]=-1; ok=l>=0; n=np.bincount(l[ok],minlength=len(P)); C=np.c_[np.bincount(l[ok],G[ok,0],len(P)),np.bincount(l[ok],G[ok,1],len(P))]/np.maximum(n,1)[:,None]; mv=(n>20)&(P[:,0]>d)&(P[:,0]<w-d)&(P[:,1]>d)&(P[:,1]<h-d); P[mv]=.45*P[mv]+.55*C[mv]
    q,i=cKDTree(P).query(G,k=2,workers=1); e=(q[:,1]-q[:,0]).reshape(H,W)      # distance to the seam
    lab=i[:,0].reshape(H,W); tt=(2*q[:,0]/np.maximum(q[:,0]+q[:,1],1e-6)).reshape(H,W); hgt=relief*np.clip(1-(tt*(1+groove*.5/ground))**2.4,0,1)**.75
    for e_ in big: r=ell(G,e_).reshape(H,W); a_=max(e_[2],e_[3]); hb=(relief+.09*2*a_)*np.clip(1-np.clip(r,0,1.)**3.2,0,1)**.5; seam=(np.abs(r-1)*min(e_[2],e_[3]))<groove*.8; hgt=np.where(r<1,np.maximum(hb,.15),hgt); hgt=np.where(seam,0,hgt); lab=np.where(r<1,len(P)+int(e_[0]*7+e_[1])%50,lab)
    hgt=nd.gaussian_filter(hgt,.8); gy,gx=np.gradient(hgt*k); nz=1/np.sqrt(1+gx**2+gy**2); L=np.array([-.55,-.62,.56]); sh=np.clip((-gx*L[0]-gy*L[1]+L[2])*nz,0,1)
    v=1+.06*rng.standard_normal(len(P)+60)[lab]; base=np.array([.42,.325,.25]); deep=np.clip(hgt/(relief*.45),0,1)[...,None]
    im=base*(.62+.38*deep)*v[...,None]*(.35+1.05*sh[...,None]); return np.clip(im,0,1)
up=patch(200,150,4.5,[(52,48,19,14,20),(150,60,12,9.5,-10),(104,121,21,15.5,35)],True,.5,.10)
import json
xs=[(q['centre'][0],q['centre'][1],q['long'],q['short'],q['angle_deg']) for q in json.load(open(D+'surface.json'))['outlines']['ossicles_neck_USNM4934']['ellipses']]
xs=np.array(xs); print(len(xs),xs[:,:2].min(0),xs[:,:2].max(0),np.median(np.sqrt(xs[:,2]*xs[:,3]))); xs[:,0]-=xs[:,0].min()+2; xs[:,1]-=xs[:,1].min()+34; xs=[tuple(v) for v in xs]
ne=patch(200,150,4.0,xs,False,.5,.14); el=patch(200,150,7.5,[(48,42,24,20,10),(118,52,16,14,40),(60,112,19,17,-20),(150,116,23,19,5),(172,38,15,13,60)],True,.8,.10)
W=up.shape[1]; g=np.ones((up.shape[0]+70,W*3+40,3)); 
for n,a in enumerate((up,ne,el)): g[60:60+a.shape[0],10+n*(W+10):10+n*(W+10)+W]=a
o=Image.fromarray((g*255).astype(np.uint8)); d=ImageDraw.Draw(o); f=ImageFont.load_default(24)
for n,s in enumerate(('upper flank: ground scales 4.5 mm, large 12-21 mm about 105 mm apart','side of the neck: scales over the ossicles of USNM 4934 (true places), 4 mm between','upper arm and elbow: ground 7.5 mm, large 15-24 mm about 70 mm apart')): d.text((14+n*(W+10),8),s,fill='black',font=f); d.line([(20+n*(W+10),52),(20+n*(W+10)+int(50*k),52)],fill='black',width=6); d.text((30+n*(W+10)+int(50*k),34),'50 mm',fill='black',font=f)
o.save(D+'figures/plan_skin_patches.png'); print(o.size)
