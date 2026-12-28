"""Consistency tests of the skeleton part (joints, ground, volumes, lengths). Reads json only."""
import json, sys, math
import numpy as np
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
r=json.load(open(P+'skeleton.json'))['recommendation']
J={j['name']:np.array(j['position'],float) for j in r['joints'] if j.get('position')}
def d(a,b): return float(np.linalg.norm(J[a]-J[b]))
print('--- joint spacing')
for a,b,w in [('hip','knee',.670),('knee','ankle',.738),('ankle','base of toe III (middle)',.365),('shoulder','elbow',.272),('elbow','wrist',.248)]:
    x=d(a,b); print(f'{a}-{b}: {x:.4f} stated {w} diff {100*(x/w-1):+.2f} %')
def chain(keys,w):
    for (a,b),v in zip(zip(keys,keys[1:]),w):
        x=1000*d(a,b); print(f'   {a[:44]:44s} -> {b[:40]:40s} {x:6.1f} mm stated {v} {100*(x/v-1):+.1f} %')
n=list(J)
f=lambda s:[k for k in n if s in k]
for t,w in (('toe II (inner)',(118.5-0,)),):
    pass
chain(['base of toe II (inner)','joint 1 of toe II (inner)','joint between the last bone and the claw of toe II (inner)','bone tip of the claw of toe II (inner)'],(126,78,110))
chain(['base of toe III (middle)','joint 1 of toe III (middle)','joint 2 of toe III (middle)','joint between the last bone and the claw of toe III (middle)','bone tip of the claw of toe III (middle)'],(118,91,65,107))
chain(['base of toe IV (outer)','joint 1 of toe IV (outer)','joint 2 of toe IV (outer)','joint 3 of toe IV (outer)','joint between the last bone and the claw of toe IV (outer)','bone tip of the claw of toe IV (outer)'],(82,57,43,35,82))
chain(['base of first toe','joint between the last bone and the claw of first toe','bone tip of the claw of first toe'],(68,62))
chain(['base of finger I (big claw)','joint between the last bone and the claw of finger I (big claw)','bone tip of the claw of finger I (big claw)'],(121,128))
chain(['base of finger II (longest)','joint 1 of finger II (longest)','joint between the last bone and the claw of finger II (longest)','bone tip of the claw of finger II (longest)'],(95,88,98))
chain(['base of finger III (small)','joint 1 of finger III (small)','joint 2 of finger III (small)','joint between the last bone and the claw of finger III (small)','bone tip of the claw of finger III (small)'],(46,36,45,69))
for a in ('base of finger I (big claw)','base of finger II (longest)','base of finger III (small)'): print('   wrist ->',a,round(1000*d('wrist',a),1))
print('--- angles')
def ang(a,b): 
    v=J[b]-J[a]; return math.degrees(math.atan2(v[0],-v[2]))
print('thigh',ang('hip','knee'),'shank',ang('knee','ankle'),'metatarsus',ang('ankle','base of toe III (middle)'))
def inner(a,b,c):
    u=J[a]-J[b]; v=J[c]-J[b]; return math.degrees(math.acos(u@v/np.linalg.norm(u)/np.linalg.norm(v)))
print('knee inside',inner('hip','knee','ankle'),'ankle inside',inner('knee','ankle','base of toe III (middle)'),'elbow',inner('shoulder','elbow','wrist'),'toe base',inner('ankle','base of toe III (middle)','joint 1 of toe III (middle)'))
print('--- lengths')
sp=r['spine_centres']['points']
S=np.array([p['centre'] for p in sp]); names=[p['vertebra'] for p in sp]
print(len(sp),names[0],names[-1])
sj={j['name']:np.array(j['position']) for j in r['spine_joints']}
js=np.array([p.get('joint_spacing_mm') or 0 for p in sp])/1000
def tot(pref): return sum(j for nme,j in zip(names,js) if nme.startswith(pref))
print('sums of joint spacing: C',tot('C')-tot('Ca'),'B',tot('B'),'S',tot('S'),'Ca',tot('Ca'))
print('path along centres C1..Ca48',np.sum(np.linalg.norm(np.diff(S,axis=0),axis=1)))
snout=np.array(r['head_placement']['snout_tip_here']); sk=sj['skull on neck']
print('skull joint-snout',np.linalg.norm(snout-sk),'neck joints',[k for k in sj])
print('horizontal length',snout[0]-sj['tail tip'][0] if 'tail tip' in sj else None)
