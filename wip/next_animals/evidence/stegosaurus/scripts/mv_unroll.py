"""Straighten the vertebral column of the NHMUK R36730 scan: coordinates (s along the column, w to the animal's left, v up).
s runs backward from the front of the neck to the tail tip, in metres (scale 10 m per file unit). Own code."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np
from scipy.interpolate import splprep,splev,UnivariateSpline
from scipy.spatial import cKDTree
import mv_render as M
A,R=M.A,M.R
NECK=[40,92,85,83,35,82,68,67,57,44,47,31,36,29,32,15,24,3,22,26,30]
TAIL=[8,41,45,52,17,53,70,33,84,87,95,96,94,54,25,106,105,74,111,120,125,128,139,144,148,170,129,146,203,206,204,215,216,223,225]
PL={1:194,2:179,3:167,4:157,5:104,6:90,7:39,8:18,9:13,10:12,11:10,12:4,13:2,14:9,15:7,16:16,17:38,18:77,19:97}
SP={'L1':76,'R1':79,'L2':98,'R2':93}
Z=np.array([0,0,1.])
def curve(c,ds=0.005,sm=2e-4):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
    f=[UnivariateSpline(d,c[:,k],s=sm*len(d)/20,k=3) for k in range(3)]
    s=np.arange(-0.25,d[-1]+0.25,ds); 
    s=np.clip(s,0,d[-1]); s=np.unique(s)
    p=np.stack([g(s) for g in f],1)
    # straight extension at both ends
    t0=p[0]-p[4]; t0/=np.linalg.norm(t0); t1=p[-1]-p[-5]; t1/=np.linalg.norm(t1)
    n=int(0.3/ds); p=np.r_[p[0]+t0*ds*np.arange(n,0,-1)[:,None],p,p[-1]+t1*ds*np.arange(1,n+1)[:,None]]
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return s,p
def frame(s,p):
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    u=Z-(t@Z)[:,None]*t; u/=np.linalg.norm(u,axis=1)[:,None]
    l=np.cross(t,u)            # t points backward, u up -> t x u points to the animal's left when forward=-t : (-x) x z = +y
    return t,u,l
def project(q,s,p,t,u,l,tree=None):
    tree=tree or cKDTree(p); _,k=tree.query(q); k=np.clip(k,1,len(p)-2)
    d=q-p[k]; ds=np.einsum('ij,ij->i',d,t[k])
    # one correction step
    s2=s[k]+ds; P2=np.stack([np.interp(s2,s,p[:,i]) for i in range(3)],1); d=q-P2; kk=np.clip(np.searchsorted(s,s2),0,len(s)-1)
    return s2,np.einsum('ij,ij->i',d,l[kk]),np.einsum('ij,ij->i',d,u[kk])
def build():
    c=[]
    sac=A[R==0]; sc=[]
    for r in NECK: c.append(A[R==r].mean(0))
    a=A[R==30].mean(0); b=A[(R==8)&(A[:,0]>A[R==8][:,0].max()-0.11)].mean(0)
    for k in (0.2,0.4,0.6,0.8): c.append(a+(b-a)*k)
    for r in TAIL: c.append(A[R==r].mean(0))
    c=np.array(c)
    # sort out-of-order small pieces: keep order by nearest neighbour is given; drop pieces that step back
    keep=[0]
    for i in range(1,len(c)):
        if np.linalg.norm(c[i]-c[keep[-1]])>0.01: keep.append(i)
    c=c[keep]
    col=np.isin(R,NECK+TAIL+[0]); Q=A[col]
    s,p=curve(c); nosac=(R[col]!=0)&(R[col]!=15)
    k0=cKDTree(p).query(A[R==30].mean(0))[1]; k1=cKDTree(p).query(b)[1]; smin,smax=s[k0]+0.05,s[k1]-0.05; print('sacrum range',smin,smax)
    for it in range(6):
        t,u,l=frame(s,p); S,W,V=project(Q,s,p,t,u,l)
        m=np.abs(W)<0.035
        b=np.full(len(s),np.nan)
        order=np.argsort(S[m]); Sm=S[m][order]; Vm=V[m][order]
        for i in range(len(s)):
            a,bb=np.searchsorted(Sm,[s[i]-0.03,s[i]+0.03])
            if bb-a>40: b[i]=np.percentile(Vm[a:bb],1.0)
        g=(s>smin)&(s<smax)
        ok=np.isfinite(b)&~g; 
        half=np.interp(s,[0.3,0.6,1.3,2.6,3.6,4.4,5.2],[0.022,0.024,0.045,0.05,0.045,0.035,0.012])
        sh=np.interp(s,s[ok],b[ok])+half
        from scipy.ndimage import gaussian_filter1d
        # sideways: middle between the left and right side of the vertebral body
        m2=(np.abs(V)<0.035)&(np.abs(W)<0.075)&nosac; o2=np.argsort(S[m2]); S2=S[m2][o2]; W2=W[m2][o2]; wm=np.full(len(s),np.nan)
        for i in range(len(s)):
            a,bb=np.searchsorted(S2,[s[i]-0.03,s[i]+0.03])
            if bb-a>60 and not g[i]: wm[i]=np.median(W2[a:bb])
        ow=np.isfinite(wm); sw=gaussian_filter1d(np.interp(s,s[ow],wm[ow]),10)
        sh=gaussian_filter1d(sh,10); p=p+u*sh[:,None]+l*sw[:,None]
        p=np.stack([gaussian_filter1d(p[:,k],6,mode='nearest') for k in range(3)],1)
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return s,p
if __name__=="__main__":
    s,p=build(); np.savez(M.OUT+'column_curve.npz',s=s,p=p); print(s[-1],p[0],p[-1])
