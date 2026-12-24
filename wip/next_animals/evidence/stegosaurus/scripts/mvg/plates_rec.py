"""Plates of the RECOMMENDED skeleton (bone researcher) against the recommended joint limits and the named poses: smallest distance of neighbours,
and first contact per joint without the fused joints of the hips (own code)."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg']
sys.argv=[sys.argv[0]]+sys.argv[1:]
from seats_rec import *
FIX={'S1','S2','S3','S4','CD1'}                          # joint in front of these vertebrae: fused
def relt(i,j,up,side):                                    # tables {vertebra BEHIND the joint: degrees}; rear end up / to the left +
    R=np.eye(3); cur=P[i].copy(); t=np.zeros(3)
    for k in range(i+1,j+1):
        mid=(P[k-1]+P[k])/2; cur=cur+R@(mid-P[k-1]); n=COL[k]
        if n not in FIX: R=R@Rz(-np.radians(side.get(n,0.)))@Ry(np.radians(up.get(n,0.)))
        cur=cur+R@(P[k]-mid); t=cur-R@P[k]
    return R,t
CD=lambda t:{('CD%d'%k):v for a,b,v in t for k in range(a,b+1)}
NECKB=['D1']+['CV%d'%i for i in range(13,2,-1)]+['C2']    # vertebra behind each of the 13 neck joints, from the base: D1 = joint C13/D1 ... C2 = joint atlas/axis
def NK(rear,front): return {**{k:rear for k in NECKB[:6]},**{k:front for k in NECKB[6:]}}
TR={('D%d'%k):1. for k in range(2,15)}
scale=lambda t,f:{k:f*v for k,v in t.items()}
L=CD([(2,6,2.5),(7,20,4),(21,35,5),(36,46,4)]); UP=CD([(2,46,2.)]); ST=CD([(2,14,1.5),(15,46,.7)])
POSES={'tail limit left':({},L),'tail limit right':({},scale(L,-1)),'tail 219 deg left':({},CD([(2,6,3),(7,20,5),(21,35,6),(36,46,4)])),'tail 219 deg right':({},scale(CD([(2,6,3),(7,20,5),(21,35,6),(36,46,4)]),-1)),
 'tail up 2 deg':(UP,{}),'tail up 2.5 deg':(CD([(2,46,2.5)]),{}),'tail up 3 deg':(CD([(2,46,3.)]),{}),'strike left':(ST,scale(L,.7)),'strike right':(ST,scale(L,-.7)),'strike full left':(ST,L),'strike full right':(ST,scale(L,-1)),
 'neck 6 left':({},NK(6,6)),'neck 6 right':({},NK(-6,-6)),'neck 7 left':({},NK(7,7)),'neck up 2/4':(NK(2,4),{}),'neck up 3/5':(NK(3,5),{}),'neck up 2/4 + 6 left':(NK(2,4),NK(6,6)),'neck up 2/4 + 6 right':(NK(2,4),NK(-6,-6)),
 'trunk 2 left':({},scale(TR,2)),'trunk 2 right':({},scale(TR,-2)),'trunk up 2':(scale(TR,2),{}),'trunk up 2 + 2 left':(scale(TR,2),scale(TR,2)),'trunk up 2 + 2 right':(scale(TR,2),scale(TR,-2)),'tail up 2 + left':(UP,L),'tail up 2 + right':(UP,scale(L,-1))}
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); X={num(n):pts(n) for n in pl}; seats={k:COL.index(rec[k]['over_vertebra']) for k in X}; X={k:v for k,v in X.items() if lo<=k<=hi+2}
    trees={k:cKDTree(v) for k,v in X.items()}; Qs={k:v[:6000] for k,v in X.items()}; out=dict(poses={},pairs={})
    for nm,(u,s_) in POSES.items():
        for a in range(lo,hi+1):
            for b in(a+1,a+2):
                if b not in X: continue
                i,j=seats[a],seats[b]
                if not any(COL[k] in u or COL[k] in s_ for k in range(i+1,j+1)): continue
                R,t=relt(i,j,u,s_); q=trees[a].query(Qs[b]@R.T+t,distance_upper_bound=.045)[0].min()
                if np.isfinite(q): out['poses'].setdefault(nm,{})['%d-%d'%(a,b)]=round(1000*float(q))
    for nm,v in out['poses'].items(): print(nm,v)
    for a in range(lo,hi+1):
        for b in(a+1,a+2):
            if b not in X: continue
            i,j=seats[a],seats[b]; free=[COL[k] for k in range(i+1,j+1) if COL[k] not in FIX]; r=dict(free_joints=len(free))
            for d_,(u,s_) in dict(left=(0,1),right=(0,-1),up=(1,0)).items():
                r[d_+'_bone']=r[d_+'_horn']=None
                for th in np.arange(0,12.01,.5):
                    R,t=relt(i,j,{k:u*th for k in free},{k:s_*th for k in free}); q=trees[a].query(Qs[b]@R.T+t,distance_upper_bound=.03)[0].min()
                    if q<.02 and r[d_+'_horn'] is None: r[d_+'_horn']=float(th)
                    if q<.005: r[d_+'_bone']=float(th); break
            if any(v is not None for k,v in r.items() if k!='free_joints'): out['pairs']['%d-%d'%(a,b)]=r; print(a,b,COL[i],COL[j],r)
    out['seats']={k:[COL[i],rec[k]['side'],round(float(P[i][0]),3),rec[k]['base_middle_bone'][0]] for k,i in sorted(seats.items())}
    json.dump(out,open(R0+'work/plates_recommended_%d.json'%lo,'w'))
