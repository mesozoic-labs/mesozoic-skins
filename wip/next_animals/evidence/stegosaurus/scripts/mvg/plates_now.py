"""Do the plates in standing_bones_sophie.npz stand where skeleton.json now recommends them? Which vertebra lies under the middle of each base? (own code, reads only)"""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg']
from seats_rec import *
import json
for n in sorted(pl,key=num):
    k=num(n); r=rec[k]; q=V[np.unique(F[bone==names.index(n)])]; top=q[q[:,2].argmax()]
    bm=np.array(r['base_middle_bone']); mid=(np.array(r['base_rear_bone'])+np.array(r['base_front_bone']))/2; sm=(np.array(r['skin_rear'])+np.array(r['skin_front']))/2
    d=cKDTree(q).query(bm)[0]
    print(k,r['side'],'highest in npz',np.round(top,2),'in json',np.round(r['highest_point'],2),'| base middle to nearest bone %.0f mm'%(1000*d),'| over',r['over_vertebra'],'mine',COL[seat(bm)],'middle of base line',COL[seat(mid)],'middle of skin line',COL[seat(sm)],'| x base %.3f skin %.3f to %.3f'%(bm[0],r['skin_rear'][0],r['skin_front'][0]))
S2=json.load(open(R0+'work/spine_final.json')); print({k:[round(x,3) for x in S2['centre'][k]] for k in('C1','CV13','D1','D14','S1','CD1','CD2','CD3','CD4','CD46')})
