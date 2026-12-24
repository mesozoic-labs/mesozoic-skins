"""First contact per joint, and smallest distance at the limits and in the poses, with every plate base set 10 mm farther out than in skeleton.json
(own code). Writes work/plates_out10_<lo>.json. Usage: lo hi [offset in mm]"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg']
from plates_rec import *
if __name__=='__main__':
    lo,hi=int(sys.argv[1]),int(sys.argv[2]); off=float(sys.argv[3])/1000 if len(sys.argv)>3 else .010
    X={num(n):pts(n,22000) for n in pl}; seats={k:COL.index(rec[k]['over_vertebra']) for k in X}; X={k:v+np.array([0,off*(1 if rec[k]['side']=='left' else -1),0]) for k,v in X.items() if lo<=k<=hi+2}
    trees={k:cKDTree(v) for k,v in X.items()}; Qs={k:v[:6000] for k,v in X.items()}; out=dict(offset_mm=off*1000,poses={},pairs={},rest={})
    for a in range(lo,hi+1):
        for b in(a+1,a+2):
            if b not in X: continue
            i,j=seats[a],seats[b]; q=trees[a].query(Qs[b],distance_upper_bound=.06)[0].min()
            if np.isfinite(q): out['rest']['%d-%d'%(a,b)]=round(1000*float(q))
            for nm,(u,s_) in POSES.items():
                if not any(COL[k] in u or COL[k] in s_ for k in range(i+1,j+1)): continue
                R,t=relt(i,j,u,s_); q=trees[a].query(Qs[b]@R.T+t,distance_upper_bound=.03)[0].min()
                if np.isfinite(q): out['poses'].setdefault(nm,{})['%d-%d'%(a,b)]=round(1000*float(q))
            free=[COL[k] for k in range(i+1,j+1) if COL[k] not in FIX]; r=dict(free_joints=len(free))
            for d_,(u,s_) in dict(left=(0,1),right=(0,-1),up=(1,0)).items():
                r[d_+'_bone']=None
                for th in np.arange(0,12.01,.5):
                    R,t=relt(i,j,{k:u*th for k in free},{k:s_*th for k in free}); q=trees[a].query(Qs[b]@R.T+t,distance_upper_bound=.03)[0].min()
                    if q<.005: r[d_+'_bone']=float(th); break
            if any(v is not None for k,v in r.items() if k!='free_joints'): out['pairs']['%d-%d'%(a,b)]=r
    print('rest',out['rest']); [print(k,v) for k,v in out['poses'].items()]; [print(k,v) for k,v in out['pairs'].items()]
    json.dump(out,open(R0+'work/plates_out%d_%d.json'%(round(off*1000),lo),'w'))
