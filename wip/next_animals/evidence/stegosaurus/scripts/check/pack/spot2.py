# spot checks, part 2: joint centres by own ball fits on the bones of the scan (left and right are mirror images in this file)
import numpy as np, json
from scipy.optimize import least_squares
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b,n=d['v'],d['f'],d['bone'],[str(x) for x in d['names']]
def pts(name): i=n.index(name); return v[np.unique(f[b==i])]
def ball(p,c0,r0,trim=.85,it=8):
    """ball through the points; the worst points are left out"""
    q=p
    for _ in range(it):
        s=least_squares(lambda x: np.linalg.norm(q-x[:3],axis=1)-x[3],[*c0,r0],loss='soft_l1',f_scale=.004).x
        e=np.abs(np.linalg.norm(p-s[:3],axis=1)-s[3]); q=p[e<=np.quantile(e,trim)]; c0,r0=s[:3],s[3]
    return s,np.median(e)
for k in('femur_L','shin_L','foot_L','humerus_L','forearm_L','hand_L','scapula_L','hip_block'): p=pts(k); print(k,len(p),np.round(p.min(0),3),np.round(p.max(0),3))
F=pts('femur_L'); J=json.load(open(B+'work_check/fixed.json'))['rec']['joints']; J={q['name']:q['position'] for q in J}; print({k:v for k,v in J.items()})
# head of the thigh bone: the inner upper end
z=F[:,2]; y=F[:,1]
for h in(.07,.09,.11):
    head=F[(F[:,1]<F[:,1].min()+h)&(z>z.max()-.16)]; s,e=ball(head,[0,.25,1.47],.06); print('femur head, inner %d mm: centre'%(1000*h),np.round(s[:3],3),'radius %.3f'%s[3],'median miss %.4f'%e,len(head))
# knee: rear and lower faces of the two knobs; cylinder across (axis along y): fit circles in slices
low=F[z<z.min()+.10]; print('distal end box',np.round(low.min(0),3),np.round(low.max(0),3))
def circle(p,x0):
    s=least_squares(lambda q: np.hypot(p[:,0]-q[0],p[:,1]-q[1])-q[2],x0,loss='soft_l1',f_scale=.003).x; return s
for a,bb in((.20,.27),(.27,.33),(.33,.42)):
    q=low[(low[:,1]>=a)&(low[:,1]<bb)]
    if len(q)<20: continue
    lowp=q[q[:,2]<z.min()+.06]; s=circle(lowp[:,[0,2]],[.03,.73,.05]); print('knob slice y %.2f-%.2f'%(a,bb),'centre x %.3f z %.3f r %.3f'%tuple(s),len(lowp))
