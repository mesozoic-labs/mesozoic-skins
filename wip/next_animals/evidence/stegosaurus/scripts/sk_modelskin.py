"""Soft surface (MuJoCo skins) of the main project model at rest, hip based axes. Reads the model only."""
import numpy as np,mujoco
def quat(q):
    w,x,y,z=q; return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def skins(m,D):
    o=[]
    for k in range(m.nskin):
        a0,n0=m.skin_vertadr[k],m.skin_vertnum[k]; v=m.skin_vert[a0:a0+n0]; out=np.zeros((n0,3)); wt=np.zeros(n0)
        for b in range(m.skin_boneadr[k],m.skin_boneadr[k]+m.skin_bonenum[k]):
            bd=m.skin_bonebodyid[b]; Rb=D.xmat[bd].reshape(3,3)@quat(m.skin_bonebindquat[b]).T; t=D.xpos[bd]-Rb@m.skin_bonebindpos[b]; i=m.skin_bonevertadr[b]+np.arange(m.skin_bonevertnum[b]); vi,w=m.skin_bonevertid[i],m.skin_bonevertweight[i]; out[vi]+=w[:,None]*(v[vi]@Rb.T+t); wt[vi]+=w
        o.append((out/np.maximum(wt,1e-9)[:,None]+[.62,0,0],m.skin_face[m.skin_faceadr[k]:m.skin_faceadr[k]+m.skin_facenum[k]].copy()))
    return o
def slicez(v,f,z):
    T=v[f]; s=[]
    for P in T[(T[:,:,2].min(1)<z)&(T[:,:,2].max(1)>z)]:
        for i,j in ((0,1),(1,2),(2,0)):
            if (P[i,2]-z)*(P[j,2]-z)<0: s.append(P[i]+(P[j]-P[i])*(z-P[i,2])/(P[j,2]-P[i,2]))
    s=np.array(s); return s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max()
