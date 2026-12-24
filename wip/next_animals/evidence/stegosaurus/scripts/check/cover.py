import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r,o=load(); import json as _j; r=_j.load(open(B+'work_check/fixed.json'))['rec']; K=Skin(r,o,'outline')
z=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
for n,w in (('femur_L','hind'),('shin_L','hind'),('foot_L','hind'),('humerus_L','fore'),('forearm_L','fore'),('hand_L','fore')):
    i=names.index(n); P=v[np.unique(f[b==i])]; d=K.limb_out(P,w); db=K.body_out(P)[0]; d=np.minimum(d,db)*1000
    print(n)
    for z0 in np.arange(0,1.5,.06):
        m=(P[:,2]>=z0)&(P[:,2]<z0+.06)
        if m.sum()<4: continue
        q=P[m]; e=d[m]; j=np.argmax(e); L=K.hind if w=='hind' else K.fore; zz=np.array([k['z'] for k in L])[::-1]; g=lambda k: np.interp(z0+.03,zz,np.array([h[k] for h in L])[::-1])
        print('  z %.2f-%.2f least cover %5.0f mm at x %.3f y %.3f | bone x %.3f..%.3f y %.3f..%.3f | skin x %.3f..%.3f y %.3f..%.3f'%(z0,z0+.06,-e[j],q[j,0],q[j,1],q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),g('x_rear'),g('x_front'),g('y_inner'),g('y_outer')))
