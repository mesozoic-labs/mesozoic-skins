# spot checks, part 3: ankle, shoulder, elbow, wrist by circle fits
import numpy as np, json
from scipy.optimize import least_squares
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b,n=d['v'],d['f'],d['bone'],[str(x) for x in d['names']]
def pts(name): i=n.index(name); return v[np.unique(f[b==i])]
def circle(p,x0): return least_squares(lambda q: np.hypot(p[:,0]-q[0],p[:,1]-q[1])-q[2],x0,loss='soft_l1',f_scale=.003).x
def ball(p,x0): return least_squares(lambda q: np.linalg.norm(p-q[:3],axis=1)-q[3],x0,loss='soft_l1',f_scale=.004).x
S=pts('shin_L'); lo=S[S[:,2]<.24]
print('shin lower end box',np.round(lo.min(0),3),np.round(lo.max(0),3))
for a,c in((.20,.26),(.26,.32),(.32,.38)):
    q=lo[(lo[:,1]>=a)&(lo[:,1]<c)&(lo[:,2]<.21)]; s=circle(q[:,[0,2]],[-.04,.2,.04]); print('ankle roller y %.2f-%.2f'%(a,c),np.round(s,3),len(q))
H=pts('humerus_L'); ax=np.array([1.133,.301,.554])-np.array([1.34,.28,.842]); ax/=np.linalg.norm(ax)
t=(H-np.array([1.34,.28,.842]))@ax; print('upper arm along its axis: from %.3f to %.3f m (0 = shoulder joint)'%(t.min(),t.max()))
up=H[t<.06]; s=ball(up,[1.34,.28,.842,.05]); print('upper end of the arm bone, ball',np.round(s,3),len(up))
q=H[t<.03]; print('top points middle',np.round(q.mean(0),3))
dn=H[t>t.max()-.07]; 
# axis across the elbow: main direction of the lower end square to the shaft
c=dn.mean(0); u,sv,w=np.linalg.svd(dn-c-((dn-c)@ax)[:,None]*ax,full_matrices=False); e=w[0]; k=np.cross(e,ax); print('axis across the elbow',np.round(e,2))
for lo_,hi in((-.07,-.02),(-.02,.03),(.03,.08)):
    m=((dn-c)@e>=lo_)&((dn-c)@e<hi)&(t[t>t.max()-.07]>t.max()-.045); p=np.c_[(dn-c)@ax,(dn-c)@k][m]
    if m.sum()<15: continue
    s=circle(p,[0,0,.03]); print('elbow knob',np.round(c+s[0]*ax+s[1]*k+(lo_+hi)/2*e,3),'r %.3f'%s[2],m.sum())
R=pts('forearm_L'); print('forearm box',np.round(R.min(0),3),np.round(R.max(0),3)); lo=R[R[:,2]<.21]; print('forearm lower end middle',np.round(lo.mean(0),3)); h=pts('hand_L'); hi=h[h[:,2]>.13]; print('hand upper end middle',np.round(hi.mean(0),3),'top %.3f'%h[:,2].max())
sc=pts('scapula_L'); near=sc[np.linalg.norm(sc-np.array([1.34,.28,.842]),axis=1)<.11]; print('shoulder socket nearest bone points',len(near),np.round(near.mean(0),3)); print('distance joint to nearest scapula point %.3f, to nearest humerus point %.3f'%(np.linalg.norm(sc-np.array([1.34,.28,.842]),axis=1).min(),np.linalg.norm(H-np.array([1.34,.28,.842]),axis=1).min()))
