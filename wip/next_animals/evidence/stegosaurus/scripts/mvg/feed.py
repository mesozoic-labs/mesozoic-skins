"""Feeding low: beak height against neck bend and lowered chest (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np
from axial import *
from gait import two
hip=np.array([0,0,1.48]); sh=np.array([1.34,0,.842])
def lower(pitch,p):                                            # trunk turned about the hips, front end down by pitch
    a=np.radians(pitch); q=np.array(p)-hip; return hip+Ry(a)@q
for pitch in(0,3,5,7,9):
    s=lower(pitch,sh)
    for base,front,sk in((4,4,20),(6,2,10),(7,1,0),(8,0,0),(8,2,20)):
        up={k:-(base if i<7 else front) for i,k in enumerate(NK)}
        n=neck(up,{},-sk); b=lower(pitch,n['beak']); e=lower(pitch,n['eye'])
        d=n['beak']-n['head_joint']; ang=np.degrees(np.arctan2(-d[2],d[0]))+pitch
        print('trunk %d deg, shoulder height %.2f | D2..C8 7 joints %g, front 6 joints %g, skull %g (sum %g): beak x %.2f z %.2f eye z %.2f, head axis %.0f deg below level'%(pitch,s[2],base,front,sk,7*base+6*front+sk,b[0],b[2],e[2],ang))
# fore leg angles for lowered shoulders, wrist at .175 under it
for h in(.842,.80,.75,.70,.65,.60,.55):
    for dx in(-.15,-.10,0.):
        q=two(.355,.3845,dx,.175-h,-1)
        if q: print('shoulder %.2f wrist %.2f behind: upper arm %.0f forearm %.0f elbow inside angle %.0f, elbow %.2f behind and %.2f above ground'%(h,-dx,*q,-.355*np.sin(np.radians(q[0])),h-.355*np.cos(np.radians(q[0]))))
