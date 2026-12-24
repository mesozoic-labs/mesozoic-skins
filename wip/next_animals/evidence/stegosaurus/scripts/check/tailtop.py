import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
from body import *
s,r,o=load(); K=Skin(r,o,'outline')
for i,q in enumerate(r['body_stations']): 
    print('%6.2f top %.3f bot %.3f hw %.3f wz %.3f fill %.2f area %.4f legs %s %s'%(q['x'],q['top'],q['bottom'],q['half_width'],q['widest_at_z'],q['fill'],q['area_m2'],q['with_legs'],q['zone']),'| half width at 10,20,40,80 mm below the top:',[round(float(np.interp(1-h/(q['top']-q['bottom']),U,K.W[i])),3) for h in (.01,.02,.04,.08)])
z=np.load(B+'standing_bones_sophie.npz',allow_pickle=True); v=z['v'].astype(float); f=z['f']; b=z['bone']; names=[str(n) for n in z['names']]
for n in ('CD33','CD34','CD35','CD36','CD38','CD39','CD40','spike_L1','spike_L2','spike_R1'):
    if n in names:
        P=v[np.unique(f[b==names.index(n)])]; print(n,P.min(0).round(3),P.max(0).round(3))
