"""Head of the posed skeleton in world axes: bone per slice, landmarks carried from the skull frame, tooth rows, openings."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; OUT=E+'work_skel/'
Z=np.load(OUT+'posed.npz'); V,F,part=Z['V'],Z['F'],Z['part']; J=json.load(open(OUT+'posed_joints.json')); SO=json.load(open(OUT+'skull_outlines.json'))
sk=V[np.unique(F[part=='skull'])]; jw=V[np.unique(F[part=='jaw'])]
q=np.array([-90,-80.]); t=np.array(SO['outlines']['skull_side']['points'] if isinstance(SO['outlines']['skull_side'],dict) else SO['outlines']['skull_side'])
print('skull side outline x %.0f..%.0f z %.0f..%.0f'%(t[:,0].min(),t[:,0].max(),t[:,1].min(),t[:,1].max()))
# similarity from skull frame (mm) to world x,z using the outline extremes: fit with the posed skull's own silhouette
F0=np.load(OUT+'skull_frames.npz'); print({k:F0[k].shape for k in F0.files}); P0=np.load(OUT+'skull_posed.npz'); print({k:P0[k].shape for k in P0.files})
def dense(m,n=250000):
    T=V[F[m]]; a=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); g=np.random.default_rng(0); k=g.choice(len(T),n,p=a/a.sum()); u=g.random((n,2)); s=np.sqrt(u[:,:1]); return (1-s)*T[k,0]+s*(1-u[:,1:])*T[k,1]+s*u[:,1:]*T[k,2]
S=dense(part=='skull'); D=dense(part=='jaw')
print('skull x %.3f..%.3f  jaw x %.3f..%.3f'%(S[:,0].min(),S[:,0].max(),D[:,0].min(),D[:,0].max()))
rows=[]
for x in np.arange(2.44,2.81,.03):
    s=S[np.abs(S[:,0]-x)<.004]; d=D[np.abs(D[:,0]-x)<.004]
    r=[round(float(x),3)]+[None if len(s)<20 else round(float(v),3) for v in ((s[:,2].max(),s[:,2].min(),np.percentile(np.abs(s[:,1]),99.5)) if len(s)>=20 else (0,0,0))]+[None if len(d)<20 else round(float(v),3) for v in ((d[:,2].max(),d[:,2].min(),np.percentile(np.abs(d[:,1]),99.5)) if len(d)>=20 else (0,0,0))]
    rows.append(r); print(r)
json.dump(rows,open(OUT+'head_slices.json','w'))
