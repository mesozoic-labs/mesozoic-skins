import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import numpy as np
from sk_lib import E
from sk_flesh import at,S
z=np.load(E+'standing_bones_sophie.npz'); v,f,b,n=z['v'],z['f'],z['bone'],[str(q) for q in z['names']]
keep=[i for i,q in enumerate(n) if q.startswith(('CD','chevron','C','D','neck_rib'))]
P=v[np.unique(f[np.isin(b,keep)])]
for x in (-.35,-.45,-.6,-.8,-1,-1.2,-1.4,-1.6,-1.8,-2,-2.2,-2.4,-2.6,1.6,1.72,1.86,2.0,2.15,2.3):
    q=P[np.abs(P[:,0]-x)<.045]; t,bo,w=at(x); 
    print('x %.2f bone half width %.3f  bone top %.3f low %.3f | skin half width %.3f (%.0f%%)  skin height %.3f (%.0f%% of bone)'%(x,np.abs(q[:,1]).max(),q[:,2].max(),q[:,2].min(),w.max(),100*w.max()/np.abs(q[:,1]).max(),t[0]-bo[0],100*(t[0]-bo[0])/np.ptp(q[:,2])))
