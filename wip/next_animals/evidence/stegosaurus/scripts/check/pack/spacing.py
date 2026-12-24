# test of the plate count: distance between neighbours against their mean length (plates 10 to 16), and the variant with 18 plates
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack')
from lib import *; import numpy as np
r=load('work_check/fixed.json')['rec']; P={p['number']:p for p in r['plates']}; c=np.array([[q['x'],q['z']] for q in r['spine_centres']]); s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
S=lambda x: np.interp(-x,-c[:,0],s)
L={n:P[n]['length_m'] for n in P}; x={n:P[n]['skin_middle'][0] for n in P}
def ratio(ns): return sum((L[a]+L[b])/2 for a,b in zip(ns,ns[1:]))
d=S(x[16])-S(x[10]); a=[10,11,12,13,14,15,16]; b=[10,11,12,13,15,16]
print('path 10 to 16 %.3f m; 19 plates %.3f -> %.2f ; 18 plates %.3f -> %.2f'%(d,ratio(a),d/ratio(a),ratio(b),d/ratio(b)))
T={10:.535,11:.560,12:.610,13:.695,14:.785}; k=np.array([q['name'] for q in r['spine_centres']]); X=dict(zip(k,c[:,0]))
dt=S(X['CD8'])-S(X['D4']); t=sum((T[i]+T[i+1])/2 for i in range(10,14))
for f in (1080/868,1010/868): print('type: path D4 to Cd8 in Sophie %.3f m, x %.3f = %.3f; mean lengths %.3f -> %.2f'%(dt,f,dt*f,t,dt*f/t))
# even spacing with 18 plates
w=[(L[i]+L[j])/2 for i,j in zip(b,b[1:])]; pos=S(x[10])+np.r_[0,np.cumsum(w)]*d/sum(w); print('18 plates, x of 10,11,12,13,15,16:',[round(float(-np.interp(q,s,-c[:,0])),2) for q in pos])
print('ratios largest to next behind: Sophie 13:15 %.2f long %.2f high; type 14:15 %.2f, 4714 14:15 %.2f long; largest to next in front: Sophie 13:12 %.2f long, type 14:13 %.2f, 4714 %.2f'%(584/446,616/530,785/630,770/660,584/464,785/695,770/650))
