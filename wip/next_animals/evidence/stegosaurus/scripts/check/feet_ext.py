import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
for n in ('foot_L','foot_R','hand_L','hand_R'):
    P=v[np.unique(f[b==names.index(n)])]; print(n,'min',P.min(0).round(3),'max',P.max(0).round(3))
    for a,c in ((0,.03),(.03,.06),(.06,.1),(.1,.15),(.15,.2),(.2,.26)):
        m=(P[:,2]>=a)&(P[:,2]<c); 
        if m.any(): q=P[m]; print('   z %.2f-%.2f x %.3f..%.3f y %.3f..%.3f n %d'%(a,c,q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),m.sum()))
S=json.load(open(B+'surface.json'))
for k in ('plan_sole_hindfoot_right','plan_sole_forefoot_right','plan_hoof_hind_right_digit_III','plan_hoof_hind_right_digit_II','plan_hoof_hind_right_digit_IV'):
    if k in S['outlines']: O=np.array(S['outlines'][k]['points']); print(k,O.min(0).round(),O.max(0).round(),str(S['outlines'][k].get('note'))[:300])
print([k for k in S['outlines'] if k.startswith('plan_')])
