"""Bodies of the main project's training model with the corrected shape: mass, centre and inertia of each part about its own joint, from the tables of the pack alone."""
import json,sys
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check/pack'); sys.dont_write_bytecode=True
from weigh import *
def bodies(S,H,d=.0125,n=N,split=-1.787):
    A,o=weigh(S,H,d=d,n=n)
    P=grid((-4.94,-.36,.98),(1.5,.36,2.12),d); T=P[A.in_trunk(P)]; x=T[:,0]
    o['tail_base']=props(T[(x<-.29)&(x>=split)],d,1060); o['tail_distal']=props(T[x<split],d,1060)
    j={k['name']:k['position'] for k in S['joints']}
    arms=[o[k] for k in('upper_arm_outside','forearm_outside','hand')]
    pel=join([o['hip_without_thighs'],o['chest_without_thighs']]+arms+[mirror(a) for a in arms])
    B=dict(pelvis=(pel,(0,0,j['hip'][2])),neck=(o['neck'],(1.495,0,1.791)),head=(o['head'],S['head_placement']['joint_ball_here']),tail_base=(o['tail_base'],(-.290,0,1.798)),tail_distal=(o['tail_distal'],(-1.787,0,1.685)),
        thigh=(o['thigh'],j['hip']),shin=(o['shank'],j['knee']),metatarsus=(o['metatarsus'],j['ankle']),foot=(o['toes'],j['base of toe III (middle)']))
    out={}
    for k,(p,c) in B.items():
        I=p['inertia']; out[k]=dict(mass=round(float(p['mass']),1),origin=[round(float(q),4) for q in c],centre_from_origin=[round(float(a-b),4) for a,b in zip(p['centre'],c)],inertia_about_own_centre=[round(float(q),4) for q in np.diag(I)],products_xy_xz_yz=[round(float(I[0,1]),4),round(float(I[0,2]),4),round(float(I[1,2]),4)],density=round(float(p['mass']/p['volume'])))
    legs=[B[k][0] for k in('thigh','shin','metatarsus','foot')]; tot=join([B[k][0] for k in('pelvis','neck','head','tail_base','tail_distal')]+legs+[mirror(q) for q in legs])
    return A,o,out,tot
if __name__=='__main__':
    S=json.load(open(F+'skeleton.json'))['recommendation']; H=json.load(open(F+'head.json'))['recommendation']
    A,o,b,t=bodies(S,H)
    for k,v in b.items(): print(k,v)
    print('total',round(t['mass'],1),'kg centre',t['centre'].round(4),'inertia',np.diag(t['inertia']).round(0),'products xz',round(float(t['inertia'][0,2]),1)); w=whole(o); print('every place once',round(w['mass'],1),w['centre'].round(4),'volume',round(w['volume'],4))
    parts={k:round(float(o[k]['mass']),1) for k in o}; vol={k:round(float(o[k]['volume']),4) for k in o}; cen={k:[round(float(q),3) for q in o[k]['centre']] for k in o if 'centre' in o[k]}
    json.dump(dict(bodies=b,total=dict(mass=round(float(t['mass']),1),centre=t['centre'].round(4).tolist(),inertia=np.diag(t['inertia']).round(0).tolist()),once=dict(mass=round(float(w['mass']),1),centre=w['centre'].round(4).tolist(),volume=round(float(w['volume']),4),inertia=np.diag(w['inertia']).round(0).tolist()),parts_kg=parts,parts_m3=vol,parts_centre=cen),open(F+'work_check/train.json','w'),indent=1)
