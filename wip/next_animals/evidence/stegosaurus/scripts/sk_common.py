"""Shared loader for the bone researcher (skeleton part). Scan: Maidment et al. 2015 S1 3D PDF, decoded. File units; animal axes x forward=-Yraw, y left=+Xraw, z up=Zraw."""
import numpy as np
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
W=E+'papers/maidment2015/u3d/'
FIG=E+'papers/maidment2015/figs/'
OUT=E+'work_skel/'
def load(dense=True):
    rows=np.load(W+'comp_rows.npy'); r2l=rows[:,1].astype(int)
    z=np.load(W+'mesh_welded.npz'); v,f,lab=z['v'].astype(float),z['f'],z['lab']
    rank=np.full(int(max(lab.max(),r2l.max()))+1,-1); rank[r2l]=rows[:,0].astype(int)
    V=np.stack([-v[:,1],v[:,0],v[:,2]],1); vr=rank[lab]
    out=dict(V=V,F=f,vr=vr,fr=vr[f[:,0]],rows=rows)
    if dense:
        c=np.load(W+'cloud_raw.npy').astype(float); l=np.load(W+'cloud_lab.npy')
        out['C']=np.stack([-c[:,1],c[:,0],c[:,2]],1); out['cr']=np.where(l<len(rank),rank[np.minimum(l,len(rank)-1)],-1)
    return out
PL={1:194,2:179,3:167,4:157,5:104,6:90,7:39,8:18,9:13,10:12,11:10,12:4,13:2,14:9,15:7,16:16,17:38,18:77,19:97}
SP={'L1':76,'R1':79,'L2':98,'R2':93}
def plane(P,up=np.array([0,0,1.])):
    o=P.mean(0); w,e=np.linalg.eigh(np.cov((P-o).T)); n=e[:,0]
    if n[1]<0: n=-n
    u=up-n*(up@n); u/=np.linalg.norm(u); f=np.cross(n,u)
    return o,f,u,n
def raster(tri2,res,pad=3):
    """silhouette of projected triangles; returns mask, origin (u0,v0 of pixel 0,0), v up -> row down"""
    from skimage.draw import polygon
    mn=tri2.reshape(-1,2).min(0)-pad/res; mx=tri2.reshape(-1,2).max(0)+pad/res
    w,h=np.ceil((mx-mn)*res).astype(int)+1; m=np.zeros((h,w),bool)
    q=(tri2-mn)*res; q[...,1]=h-1-q[...,1]
    for t in q:
        rr,cc=polygon(t[:,1],t[:,0],m.shape); m[rr,cc]=True
        ij=np.round(t).astype(int); m[np.clip(ij[:,1],0,h-1),np.clip(ij[:,0],0,w-1)]=True
    return m,mn,h
def outline(mask,mn,h,res):
    from skimage import measure
    from scipy import ndimage as nd
    m=nd.binary_fill_holes(mask); lab,n=nd.label(m); 
    if n>1: m=lab==1+np.argmax(nd.sum(m,lab,range(1,n+1)))
    c=max(measure.find_contours(np.pad(m,1).astype(float),0.5),key=len)-1
    u=c[:,1]/res+mn[0]; v=(h-1-c[:,0])/res+mn[1]
    return np.stack([u,v],1),m
