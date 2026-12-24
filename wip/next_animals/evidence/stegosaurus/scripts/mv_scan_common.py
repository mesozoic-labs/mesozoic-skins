"""Common loader of the NHMUK R36730 scan (Maidment et al. 2015, S1 3D pdf, decoded by the bone researcher).
Animal axes: x forward = -Yraw, y left = +Xraw, z up = Zraw. rank = component rank used in the labelled pictures."""
import numpy as np
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/maidment2015/u3d/'
def load():
    z=np.load(D+'mesh_welded.npz'); v,f,lab=z['v'],z['f'],z['lab']
    rows=np.load(D+'comp_rows.npy')
    r2l=rows[:,1].astype(int); rank=np.full(int(lab.max())+1,-1); rank[r2l]=rows[:,0].astype(int)
    P=np.stack([-v[:,1],v[:,0],v[:,2]],1)
    return P,f,rank[lab],rows
def feret(p):
    from scipy.spatial import ConvexHull
    from scipy.spatial.distance import cdist
    h=p[ConvexHull(p).vertices]; D_=cdist(h,h); k=np.unravel_index(D_.argmax(),D_.shape); return D_[k],h[k[0]],h[k[1]]
