import numpy as np
z=np.load('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/standing_bones_sophie.npz'); n=[str(x) for x in z['names']]; print(n)
p=np.load('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_skel/posed.npz',allow_pickle=False); print(p.files,np.unique(p['part']))
V,F,b=z['v'],z['f'],z['bone']
for k in('femur_L','humerus_L','skull','jaw','hand_L','foot_L','sacrum'):
    m=[i for i,x in enumerate(n) if k in x]; print(k,[n[i] for i in m],[np.round(V[np.unique(F[b==i])].mean(0),2).tolist() for i in m][:4])
