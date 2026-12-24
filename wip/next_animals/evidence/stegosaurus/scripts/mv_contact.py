"""When do neighbouring plates touch? The column is laid straight, every plate is a rigid copy of its scan and follows the vertebra
under the middle of its base. Joints bend by the same angle. Own code; bones from the scan of NHMUK R36730 (Maidment et al. 2015 S1)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np, json; from mv_unroll import *
from scipy.spatial import cKDTree
z=np.load(M.OUT+'column_curve2.npz'); s,p=z['s'],z['p']; t,u,l=frame(s,p)
# joints along s (m) of the straightened column of the mount. Index k = joint in front of vertebra k (k=1 atlas ... 27 D14 ... then sacrum, Cd1..)
J={'Atlas':.275,'Axis':.312,'C3':.390,'C4':.461,'C5':.551,'C6':.645,'C7':.732,'C8':.816,'C9':.903,'C10':1.000,'C11':1.106,'C12':1.201,'C13':1.304,'D1':1.411,'D2':1.491,'D3':1.577,'D4':1.677,'D5':1.780,'D6':1.882,'D7':1.990,'D8':2.103,'D9':2.209,'D10':2.311,'D11':2.413,'D12':2.515,'D13':2.617,'D14':2.712,
'Cd1':3.058,'Cd2':3.120,'Cd3':3.187,'Cd4':3.253,'Cd5':3.318,'Cd6':3.385,'Cd7':3.445,'Cd8':3.515,'Cd9':3.584,'Cd10':3.655,'Cd11':3.732,'Cd12':3.807,'Cd13':3.890,'Cd14':3.971,'Cd15':4.040,'Cd16':4.110,'Cd17':4.192,'Cd18':4.264,'Cd19':4.336,'Cd20':4.404,'Cd21':4.471,'Cd22':4.542,'Cd23':4.612,'Cd24':4.681,'Cd25':4.747,'Cd26':4.812,'Cd27':4.873,'Cd28':4.935,'Cd29':5.001,'Cd30':5.063,'Cd31':5.125,'Cd32':5.181,'Cd33':5.239,'Cd34':5.291,'Cd35':5.345,'Cd36':5.392,'Cd37':5.444,'Cd38':5.480,'Cd39':5.522,'Cd40':5.556,'Cd41':5.590,'Cd42':5.620,'Cd43':5.648,'Cd44':5.676,'Cd45':5.702,'Cd46':5.722}
VN=list(J); JS=np.array([J[k] for k in VN])
def centre(name): i=VN.index(name); return (JS[i]+(JS[i+1] if i+1<len(JS) else JS[i]+0.02))/2 if name!='D14' else 2.75
def local(r,n=2500,seed=0):
    q=A[R==r]; rng=np.random.default_rng(seed); 
    S,W,V=project(q,s,p,t,u,l); low=V<V.min()+0.15*np.ptp(V); sb=(np.percentile(S[low],2)+np.percentile(S[low],98))/2
    P0=np.array([np.interp(sb,s,p[:,i]) for i in range(3)]); k=np.clip(np.searchsorted(s,sb),0,len(s)-1)
    d=q-P0; X=np.stack([d@t[k],d@l[k],d@u[k]],1)      # x backward along the column, y left, z up : rigid
    if len(X)>n: X=X[rng.choice(len(X),n,replace=False)]
    return sb,X
PLt={n:local(r) for n,r in PL.items()}
def seat(sb):
    """carrying vertebra index (float) at s"""
    return np.clip(np.searchsorted(JS,sb)-1,0,len(JS)-1)
def pose(theta,axis,lim=None):
    """theta(joint index)-> deg; returns function mapping (s, y, z) rigidly with vertebra m"""
    th=np.radians(theta); n=len(JS); T=[np.eye(4)]*n; cur=np.eye(4)
    for i in range(n):
        c,s_=np.cos(th[i]),np.sin(th[i]); Rm=np.eye(4)
        if axis=='side': Rm[:3,:3]=[[c,-s_,0],[s_,c,0],[0,0,1]]     # + : column behind the joint turns to the left
        else: Rm[:3,:3]=[[c,0,-s_],[0,1,0],[s_,0,c]]                 # + : column behind the joint turns up
        A1=np.eye(4); A1[0,3]=JS[i]; A2=np.eye(4); A2[0,3]=-JS[i]
        cur=cur@(A1@Rm@A2); T[i]=cur.copy()
    return T
def place(n,T,sb=None,flip=False,frac=True):
    s0,X=PLt[n]; sb=s0 if sb is None else sb
    X=X.copy(); 
    if flip: X[:,1]*=-1
    Y=np.c_[X[:,0]+sb,X[:,1],X[:,2],np.ones(len(X))]
    m=int(seat(sb)); return (Y@T[m].T)[:,:3],m
def mind(a,b): return cKDTree(a).query(b)[0].min()
def first_contact(seats,axis,sign,gap,free,flips={}):
    """smallest uniform joint angle at which each neighbouring pair comes closer than gap; free(name)->1/0 joints that bend"""
    res={}
    mask=np.array([free(k) for k in VN],float)
    ths=np.arange(0,16.01,1.0); names=sorted(seats)
    D={(a,b):[] for a,b in zip(names[:-1],names[1:])}
    D.update({(a,b):[] for a,b in zip(names[:-2],names[2:])})
    for th in ths:
        T=pose(sign*th*mask,axis); Q={n:place(n,T,seats[n],flips.get(n,False))[0] for n in names}
        for k in D: D[k].append(mind(Q[k[0]],Q[k[1]]))
    for k,d in D.items():
        d=np.array(d); w=np.flatnonzero(d<gap); res[k]=(float(d[0]),float(ths[w[0]]) if len(w) else None,float(d.min()))
    return res
def report(seats,title,flips={}):
    print('====',title)
    free=lambda k: 0 if k in('Atlas','D14','Cd1') else 1
    out={}
    for gap in (0.005,0.02):
        L=first_contact(seats,'side',+1,gap,free,flips); Rr=first_contact(seats,'side',-1,gap,free,flips); U=first_contact(seats,'up',+1,gap,free,flips); Dn=first_contact(seats,'up',-1,gap,free,flips)
        print(f' closer than {1000*gap:.0f} mm (bone to bone): pair, distance at rest mm, joints between, deg per joint: tail/neck bent left, right, up, down')
        for k in L:
            nj=int(seat(seats[k[1]])-seat(seats[k[0]]))
            f=lambda r: 'none' if r[k][1] is None else f'{r[k][1]:.1f}'
            print(f'  {k[0]:2d}-{k[1]:2d}  rest {1000*L[k][0]:4.0f}  joints {nj}  left {f(L):>5s} right {f(Rr):>5s} up {f(U):>5s} down {f(Dn):>5s}'); out[f'{k[0]}-{k[1]}@{int(1000*gap)}']=dict(rest_mm=1000*L[k][0],joints=nj,left=L[k][1],right=Rr[k][1],up=U[k][1],down=Dn[k][1])
    return out
if __name__=='__main__':
    seatsA={n:PLt[n][0] for n in PLt}
    print({n:(round(v,3),VN[int(seat(v))]) for n,v in seatsA.items()})
    oA=report(seatsA,'A: plates where the museum mount has them')
    json.dump(oA,open(M.OUT+'contact_mount.json','w'),indent=0)
