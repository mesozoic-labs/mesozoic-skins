"""Which vertebra carries which plate in the RECOMMENDED skeleton of the bone researcher (standing_bones_sophie.npz), and at which extra bend
per joint neighbouring plates touch (own code; reads the other researcher's files only)."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg','/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts']
import numpy as np, json
from scipy.spatial import cKDTree
R0='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(R0+'standing_bones_sophie.npz'); V,F,bone,names=z['v'].astype(float),z['f'],z['bone'],[str(n) for n in z['names']]
S={k:np.array(v,float) for k,v in json.load(open(R0+'work/spine_final.json'))['centre'].items()}
COL=['C1','C2']+['CV%d'%i for i in range(3,14)]+['D%d'%i for i in range(1,15)]+['S1','S2','S3','S4']+['CD%d'%i for i in range(1,47)]; COL=[c for c in COL if c in S]
P=np.array([S[c] for c in COL]); rec={p['number']:p for p in json.load(open(R0+'skeleton.json'))['recommendation']['plates']}
rng=np.random.default_rng(3)
def pts(name,n=30000):
    k=names.index(name); f=F[bone==k]; a,b,c=V[f[:,0]],V[f[:,1]],V[f[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; q=rng.choice(len(f),n,p=ar/ar.sum()); r=np.sort(rng.random((n,2)),axis=1)
    return a[q]*r[:,:1]+b[q]*(r[:,1:]-r[:,:1])+c[q]*(1-r[:,1:])
def seat(p):                          # vertebra whose slice (square to the line of the centra) holds the point p
    T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; d=np.abs(np.einsum('ij,ij->i',p-P,T)); near=np.linalg.norm(p-P,axis=1)<.55; d[~near]=9; return int(np.argmin(d))
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rel(i,j,up,side):                 # transform of vertebra j (behind i) relative to i: every joint between them bends by up / side (rear end up, rear end to the left)
    R=np.eye(3); cur=P[i].copy(); t=np.zeros(3)
    for k in range(i+1,j+1):
        mid=(P[k-1]+P[k])/2; cur=cur+R@(mid-P[k-1]); R=R@Rz(-side)@Ry(up); cur=cur+R@(P[k]-mid); t=cur-R@P[k]
    return R,t
pl=[n for n in names if n.lower().startswith('plate')]; num=lambda n:int(''.join(c for c in n if c.isdigit())[:2])
if __name__=='__main__':
    print(pl); X={num(n):pts(n) for n in pl}; seats={k:seat(np.array(rec[k]['base_middle_bone'])) for k in X}
    print({k:(COL[i],round(P[i][0],3),rec[k]['side'],rec[k]['base_middle_bone'][0]) for k,i in sorted(seats.items())})
    fixed={'D14','S1','S2','S3','S4','CD1'}; out=dict(seats={k:dict(vertebra=COL[i],side=rec[k]['side'],x_vertebra=round(float(P[i][0]),3),x_base=rec[k]['base_middle_bone'][0]) for k,i in seats.items()},pairs={})
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); X={k:v for k,v in X.items() if lo<=k<=hi+2}; trees={k:cKDTree(v) for k,v in X.items()}; Qs={k:v[:5000] for k,v in X.items()}
    for a in range(lo,hi+1):
        for b in(a+1,a+2):
            if b not in X: continue
            i,j=seats[a],seats[b]
            def d(up,si,far=.03):
                R,t=rel(i,j,np.radians(up),np.radians(si)); return trees[a].query(Qs[b]@R.T+t,distance_upper_bound=far)[0].min()
            r=dict(rest_mm=round(1000*float(d(0,0,2.)),1),joints=j-i)
            for nm,(u,s_) in dict(left=(0,1),right=(0,-1),up=(1,0),down=(-1,0)).items():
                r[nm+'_bone']=r[nm+'_horn']=None
                for th in np.arange(0,12.01,.5):
                    q=d(u*th,s_*th)
                    if q<.02 and r[nm+'_horn'] is None: r[nm+'_horn']=float(th)
                    if q<.005: r[nm+'_bone']=float(th); break
            out['pairs']['%d-%d'%(a,b)]=r; print(a,b,COL[i],COL[j],r,flush=True)
    json.dump(out,open(R0+'work/contact_recommended_%d.json'%lo,'w'),default=float)
