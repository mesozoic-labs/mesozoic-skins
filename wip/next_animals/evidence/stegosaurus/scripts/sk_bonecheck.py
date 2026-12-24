"""Long bones of the scan: length, end widths, smallest shaft width and girth (tape = convex hull) against Table 3 of M15."""
import sys,json,numpy as np
from scipy.spatial import ConvexHull
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'].astype(float),z['f'],z['bone'],[str(q) for q in z['names']]
rk=np.load(E+'work_skel/posed.npz'); V0,F0,fr,part=rk['V'].astype(float),rk['F'],rk['fr'],rk['part'].astype(str)
def tri(name): return v[f[b==n.index(name)]]
def slices(T,ax,ts):
    d=T@ax; o=[]
    for t in ts:
        s=[]
        m=(d.min(1)<t)&(d.max(1)>t)
        for P,D in zip(T[m],d[m]):
            q=[]
            for i,j in ((0,1),(1,2),(2,0)):
                if (D[i]-t)*(D[j]-t)<0: q.append(P[i]+(P[j]-P[i])*(t-D[i])/(D[j]-D[i]))
            s+=q
        o.append(np.array(s))
    return o
def measure(T,lab):
    P=np.unique(T.reshape(-1,3),axis=0); c=P.mean(0); w,e=np.linalg.eigh(np.cov((P-c).T)); ax=e[:,2]
    H=P[ConvexHull(P).vertices]; D=np.linalg.norm(H[:,None]-H[None],axis=2); i,j=np.unravel_index(D.argmax(),D.shape); L=D.max(); Lax=np.ptp(P@ax)
    lo,hi=(P@ax).min(),(P@ax).max(); ts=np.linspace(lo,hi,41)[1:-1]; g=[]; wd=[]; mn=[]
    u,w2=e[:,0],e[:,1]
    for s in slices(T,ax,ts):
        if len(s)<6: g.append(np.nan); wd.append(np.nan); mn.append(np.nan); continue
        q=np.c_[(s-c)@u,(s-c)@w2]; h=q[ConvexHull(q).vertices]; g.append(np.linalg.norm(h-np.roll(h,1,0),axis=1).sum()); th=np.radians(np.arange(0,180,2)); W=[np.ptp(h@[np.cos(a),np.sin(a)]) for a in th]; wd.append(max(W)); mn.append(min(W))
    g,wd,mn=map(np.array,(g,wd,mn)); k=len(ts); mid=slice(int(.3*k),int(.75*k)); i=int(np.nanargmin(g[mid]))+int(.3*k)
    print('%-16s greatest length %4.0f, along the axis %4.0f; girth smallest %4.0f at %.2f, half way %4.0f; widest first third %4.0f, last third %4.0f; at smallest girth: wide %3.0f narrow %3.0f'%(lab,1000*L,1000*Lax,1000*g[i],(ts[i]-lo)/(hi-lo),1000*g[k//2],1000*np.nanmax(wd[:k//3]),1000*np.nanmax(wd[-k//3:]),1000*wd[i],1000*mn[i]))
for nm in ('femur_L','femur_R','humerus_R','shin_L','shin_R','forearm_R'): measure(tri(nm),nm)
for nm in ('forearm_R','shin_L','shin_R'):
    for r in np.unique(fr[part==nm]):
        T=V0[F0[(part==nm)&(fr==r)]]
        if len(T)>150: measure(T,'%s #%d'%(nm,r))
