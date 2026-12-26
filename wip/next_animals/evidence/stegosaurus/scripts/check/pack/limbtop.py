"""From which height up do the limb sections lie inside the trunk? (from the draft)"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
from geo import *
A=Animal(evidence(sys.argv[1] if len(sys.argv)>1 else B+'work_check/part4/draft.json'))
for k in('hind','fore'):
    print(k)
    for z in np.arange(.40,1.56,.05):
        if z>A.limb[k]['z'][-1]+1e-6: break
        p=A.limb_poly(k,z)[0]; P=np.c_[p,np.full(len(p),z)]; d=A.body_sd(P)*1000; print('%.2f'%z,'outside share of the edge %.2f'%(d>0).mean(),'most outside %4.0f mm'%d.max(),'x %.2f..%.2f y %.2f..%.2f'%(p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max()))
