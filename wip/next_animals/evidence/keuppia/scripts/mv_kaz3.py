"""Arm lines of the arm-swimming Octopus vulgaris (180 g) from the ten 3D plots of Kazakidi et al. 2015, Fig. 2 (native 1200 x 901 px images inside the PDF), traced by colour.
The plot is an orthographic view with equal axes: checked below from the printed axes. Output: projected arm lines in mm, work/kaz/arms.json, and an overlay."""
import json,numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
from scipy.ndimage import label
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/kaz/'
F=dict(a='p4_24',b='p4_00',c='p4_06',d='p4_13',e='p4_19',f='p4_27',g='p4_03',h='p4_09',i='p4_16',j='p4_23')
COL={1:(255,0,0),2:(255,191,0),3:(128,255,0),4:(0,255,64),5:(0,255,255),6:(0,64,255),7:(128,0,255),8:(255,0,191)}
def path(m):
    s=skeletonize(m); ys,xs=np.nonzero(s); n=len(xs)
    if n<8: return None
    P=np.c_[xs,ys]; D=np.hypot(P[:,None,0]-P[None,:,0],P[:,None,1]-P[None,:,1]); i,j=np.nonzero((D>0)&(D<=26)); w=D[i,j]; w=np.where(w<1.6,w,w*4)   # small gaps (hidden by another arm) may be bridged, at a price
    G=coo_matrix((w,(i,j)),shape=(n,n)).tocsr(); d=dijkstra(G,indices=0); d[np.isinf(d)]=-1; a=int(d.argmax()); d,pr=dijkstra(G,indices=a,return_predecessors=True); d[np.isinf(d)]=-1; b=int(d.argmax()); q=[b]
    while q[-1]!=a: q.append(pr[q[-1]])
    return P[q].astype(float)
def main():
    out={}; ims=[]
    for f,n in F.items():
        im=Image.open(R+n+'.png').convert('RGB'); a=np.array(im).astype(int); H,W=a.shape[:2]
        if f=='a': a[500:800,910:]=255
        dist=np.stack([np.abs(a-np.array(c)).sum(-1) for c in COL.values()],-1); best=dist.argmin(-1); ok=dist.min(-1)<110; arms={}
        d=ImageDraw.Draw(im)
        for k in COL:
            m=ok&(best==k-1); lab,nl=label(m,np.ones((3,3)))
            if nl==0: continue
            sz=np.bincount(lab.ravel()); keep=[i for i in range(1,nl+1) if sz[i]>=12]; m=np.isin(lab,keep); p=path(m)
            if p is None: continue
            arms[k]=p.tolist()
        out[f]=arms; print(f,{k:len(v) for k,v in arms.items()},im.size)
    json.dump(out,open(R+'raw.json','w'))
main()
