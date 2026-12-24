"""Tiny orthographic point/mesh renderer (own code). Shades by normals estimated from the depth image."""
import numpy as np
from PIL import Image
def zbuf(P,ax_u,ax_v,ax_d,umin,umax,vmin,vmax,res,rad=0):
    """P Nx3; returns depth map (max along d = nearest to viewer looking along -d) and index map. res = px per unit"""
    u=P@ax_u; v=P@ax_v; d=P@ax_d
    W=int(np.ceil((umax-umin)*res)); H=int(np.ceil((vmax-vmin)*res))
    i=((u-umin)*res).astype(int); j=((vmax-v)*res).astype(int)
    ok=(i>=0)&(i<W)&(j>=0)&(j<H)
    idx=np.flatnonzero(ok); i=i[ok]; j=j[ok]; dd=d[ok]
    o=np.argsort(dd,kind='stable'); 
    Z=np.full((H,W),-np.inf); I=np.full((H,W),-1,int)
    Z[j[o],i[o]]=dd[o]; I[j[o],i[o]]=idx[o]
    return Z,I
def fill(Z,I,n=1):
    for _ in range(n):
        Zp=np.pad(Z,1,constant_values=-np.inf); Ip=np.pad(I,1,constant_values=-1)
        best=Z.copy(); bi=I.copy()
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                a=Zp[1+dy:1+dy+Z.shape[0],1+dx:1+dx+Z.shape[1]]; b=Ip[1+dy:1+dy+Z.shape[0],1+dx:1+dx+Z.shape[1]]
                m=(best==-np.inf)&(a>-np.inf)
                best[m]=a[m]; bi[m]=b[m]
        Z,I=best,bi
    return Z,I
def shade(Z,res,base=(205,200,185),light=(0.4,0.6,0.7),bg=255):
    m=Z>-np.inf; z=np.where(m,Z,np.nan)
    gx=np.zeros_like(z); gy=np.zeros_like(z)
    gx[:,1:-1]=(z[:,2:]-z[:,:-2])*res/2; gy[1:-1]=(z[:-2]-z[2:])*res/2
    gx=np.nan_to_num(gx); gy=np.nan_to_num(gy)
    n=np.stack([-gx,-gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    l=np.array(light)/np.linalg.norm(light)
    s=np.clip((n@l),0,1)*0.8+0.2
    im=np.full(Z.shape+(3,),bg,np.uint8)
    for k in range(3): im[...,k]=np.where(m,np.clip(base[k]*s,0,255),bg)
    return im
