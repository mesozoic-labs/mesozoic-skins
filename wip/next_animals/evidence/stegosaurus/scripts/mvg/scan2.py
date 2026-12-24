"""Search again with the upper arm never ahead of the vertical (Maidment & Barrett 2012; Maidment et al. 2012; Mallison 2010) (own code)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
from gait import *
b=dict(P,T=2.0,Dh=.74,hip=1.435,ahead_h=.43,bobh=.022,bobs=.018,roll=2.2)
def fore(p,n=120):
    A=[limb(i/n,p,'LF') for i in range(n)]; inn=np.array([a['inn'] for a in A]); up=np.array([a['up'] for a in A]); return np.isnan(inn).sum(),np.nanmin(inn),np.nanmax(inn),np.nanmin(up),np.nanmax(up)
best=[]
for S in(1.05,1.10,1.15,1.20,1.25):
    for Df in(.66,.68,.70,.72):
        for sh in(.77,.78,.79,.80,.81):
            for af in(.29,.31,.33,.35,.37):
                p=dict(b,S=S,Df=Df,sh=sh,ahead_f=af); c=fore(p,60)
                if c[0]==0 and c[4]<=1.0 and c[2]<=171: best.append((S,Df,sh,af)+tuple(round(float(x),1) for x in c[1:]))
from collections import defaultdict
g=defaultdict(list)
for r in best: g[(r[0],r[1])].append(r)
for k in sorted(g):
    r=max(g[k],key=lambda q:q[2]); print('stride %.2f duty %.2f: highest shoulder %.3f with landing %.2f ahead: elbow %.0f-%.0f, upper arm %.0f to %.0f'%r)
