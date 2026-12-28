# Orthographic render of a textured scan by point splatting. usage: head_ortho.py in.npz out.png view mm_per_px [shade]
import sys, numpy as np
from PIL import Image
def render(v,f,uv,tex,right,up,mmpp,shade=0.55,pad=10):
    v=v*1000.0; right=np.asarray(right,float); up=np.asarray(up,float); view=np.cross(right,up) # towards viewer
    a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
    n=np.cross(b-a,c-a); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-9)[:,None]
    P=v@np.stack([right,up,view],1); lo=P.min(0); hi=P.max(0)
    W=int((hi[0]-lo[0])/mmpp)+2*pad; H=int((hi[1]-lo[1])/mmpp)+2*pad
    vis=(n@view)>0; ff=f[vis]; nn=n[vis]; uu=uv[vis]
    pa,pb,pc=P[ff[:,0]],P[ff[:,1]],P[ff[:,2]]
    L=np.max([np.linalg.norm(pa[:,:2]-pb[:,:2],axis=1),np.linalg.norm(pb[:,:2]-pc[:,:2],axis=1),np.linalg.norm(pa[:,:2]-pc[:,:2],axis=1)],0)/mmpp
    k=np.clip(np.ceil(L*1.6).astype(int)+1,1,60)
    zb=np.full((H,W),-1e9); img=np.full((H,W,3),255,np.uint8)
    light=0.45*right*-1+0.55*up+0.75*view; light/=np.linalg.norm(light)
    for kk in np.unique(k):
        s=np.where(k==kk)[0]
        g=np.array([(i,j) for i in range(kk+1) for j in range(kk+1-i)],float)/kk
        w0=1-g[:,0]-g[:,1]
        for q in range(0,len(s),max(1,200000//len(g))):
            t=s[q:q+max(1,200000//len(g))]
            X=(w0[None,:,None]*pa[t][:,None]+g[None,:,0,None]*pb[t][:,None]+g[None,:,1,None]*pc[t][:,None]).reshape(-1,3)
            uvp=(w0[None,:,None]*uu[t][:,None,0]+g[None,:,0,None]*uu[t][:,None,1]+g[None,:,1,None]*uu[t][:,None,2]).reshape(-1,2)
            x=((X[:,0]-lo[0])/mmpp+pad).astype(int); y=((hi[1]-X[:,1])/mmpp+pad).astype(int)
            sh=np.repeat(np.clip(nn[t]@light,0,1),len(g))
            idx=y*W+x; o=np.lexsort((X[:,2],idx)); idx,z=idx[o],X[o,2]; last=np.r_[idx[1:]!=idx[:-1],True]
            i=idx[last]; z=z[last]; oo=o[last]
            m=z>zb.reshape(-1)[i]; i=i[m]; oo=oo[m]; zb.reshape(-1)[i]=z[m]
            th,tw=tex.shape[:2]; tu=np.clip((uvp[oo,0]%1)*tw,0,tw-1).astype(int); tv=np.clip((uvp[oo,1]%1)*th,0,th-1).astype(int)
            col=tex[tv,tu].astype(float)*(1-shade+shade*1.6*sh[oo])[:,None]
            img.reshape(-1,3)[i]=np.clip(col,0,255).astype(np.uint8)
    return img,zb,lo,hi,pad
if __name__=='__main__':
    d=np.load(sys.argv[1]); out=sys.argv[2]; vw=sys.argv[3]; mm=float(sys.argv[4])
    V={'+y':([1,0,0],[0,0,1]),'-y':([1,0,0],[0,0,1]),'top':([1,0,0],[0,1,0]),'bottom':([1,0,0],[0,-1,0]),'back':([-1,0,0],[0,0,1]),'front':([1,0,0],[0,0,1]),'px':([0,1,0],[0,0,1]),'nx':([0,-1,0],[0,0,1])}
    r,u=V[vw]; img,zb,lo,hi,pad=render(d['v'],d['f'],d['uv'],d['tex'],r,u,mm)
    Image.fromarray(img).save(out); print(out,img.shape,'lo',lo,'hi',hi)
