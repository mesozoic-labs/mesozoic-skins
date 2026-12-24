"""Orthographic mesh renderer (own code, numba): shaded picture + mask + part map."""
import numpy as np, numba as nb
from PIL import Image,ImageDraw,ImageFont
@nb.njit(cache=False)
def _rast(U,V,D,F,W,H,Z,I):
    for k in range(F.shape[0]):
        a,b,c=F[k]; x0,y0,x1,y1,x2,y2=U[a],V[a],U[b],V[b],U[c],V[c]
        den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
        xa=max(0,int(np.floor(min(x0,x1,x2)))); xb=min(W-1,int(np.ceil(max(x0,x1,x2))))
        ya=max(0,int(np.floor(min(y0,y1,y2)))); yb=min(H-1,int(np.ceil(max(y0,y1,y2))))
        if abs(den)<1e-12: continue
        for y in range(ya,yb+1):
            for x in range(xa,xb+1):
                l0=((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/den; l1=((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/den; l2=1-l0-l1
                if l0>=-1e-6 and l1>=-1e-6 and l2>=-1e-6:
                    d=l0*D[a]+l1*D[b]+l2*D[c]
                    if d>Z[y,x]: Z[y,x]=d; I[y,x]=k
def render(V,F,right,up,res,box=None,colors=None,pad=0.05,light=(-0.35,0.55,0.75)):
    """right, up = world unit vectors of the picture axes; viewer looks along -(right x up). colors = per face RGB. returns image array, dict(info)"""
    right=np.asarray(right,float); up=np.asarray(up,float); d=np.cross(right,up)
    u=V@right; v=V@up; w=V@d
    used=np.unique(F)
    if box is None:
        a,b,c,e=u[used].min(),u[used].max(),v[used].min(),v[used].max(); p=pad*max(b-a,e-c); box=(a-p,b+p,c-p,e+p)
    W=int(np.ceil((box[1]-box[0])*res)); H=int(np.ceil((box[3]-box[2])*res))
    Z=np.full((H,W),-1e30); I=np.full((H,W),-1,np.int64)
    _rast((u-box[0])*res-0.5,(box[3]-v)*res-0.5,w,F.astype(np.int64),W,H,Z,I)
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-30)
    N=np.stack([n@right,n@up,n@d],1); N*=np.where(N[:,2:]<0,-1,1)
    L=np.array(light)/np.linalg.norm(light); s=np.clip(N@L,0,1)*0.8+0.2
    im=np.full((H,W,3),255,np.uint8); m=I>=0
    col=np.array([205,200,185])[None].repeat(len(F),0) if colors is None else colors
    im[m]=(col[I[m]]*s[I[m]][:,None]).clip(0,255).astype(np.uint8)
    return im,dict(box=box,res=res,mask=m,face=I,depth=Z)
def grid(im,info,step,unit=1.,label=True,color=(120,120,200),fs=12):
    """draw a grid each `step` (world units); labels = value*unit"""
    I=Image.fromarray(im); d=ImageDraw.Draw(I); a,b,c,e=info['box']; r=info['res']; f=ImageFont.load_default(size=fs)
    k=np.ceil(a/step)
    while k*step<b:
        x=(k*step-a)*r; d.line([(x,0),(x,I.size[1])],fill=color,width=1); d.text((x+2,2),f'{k*step*unit:.0f}',fill=(0,0,160),font=f); k+=1
    k=np.ceil(c/step)
    while k*step<e:
        y=(e-k*step)*r; d.line([(0,y),(I.size[0],y)],fill=color,width=1); d.text((2,y+1),f'{k*step*unit:.0f}',fill=(160,0,0),font=f); k+=1
    return I
