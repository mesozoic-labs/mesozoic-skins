# ten spot checks after the change of hands, part 1: bones of the checked standing file against printed lengths and joints
import numpy as np, json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b,n=d['v'],d['f'],d['bone'],[str(x) for x in d['names']]
print(len(n),n[:200])
def pts(name): i=n.index(name); return v[np.unique(f[b==i])]
def far(p):
    from scipy.spatial import ConvexHull; from scipy.spatial.distance import pdist
    h=p[ConvexHull(p).vertices]; return pdist(h).max()
for k in n:
    if any(w in k.lower() for w in('femur','tibia','fibula','humer','ulna','radius','scap','skull','jaw','mandi','dent','spike','plate_13','plate_12','plate_15')): p=pts(k); print(k,'greatest length %.3f'%far(p),'box',np.round(p.min(0),3),np.round(p.max(0),3))
