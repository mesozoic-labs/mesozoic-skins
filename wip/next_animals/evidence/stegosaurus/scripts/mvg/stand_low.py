"""Lowest bone point of each hand and foot in the standing pose of the recommended skeleton, and in the walk at mid stance (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import rec, rig
from rig import *
import numpy as np
X,p=pose()
for k in('foot_L','foot_R','hand_L','hand_R'):
    m=PT==k; q=X[m]; i=q[:,2].argmin(); print(k,'lowest',np.round(q[i],3),'x range',np.round([q[:,0].min(),q[:,0].max()],3),'y range',np.round([q[:,1].min(),q[:,1].max()],3))
print({k:np.round(v,3).tolist() for k,v in p.items() if k in('ankleL','wristL','elbowL','kneeL','shoulderL','hipL','toeL','fingerL')})
print([k for k in p])
