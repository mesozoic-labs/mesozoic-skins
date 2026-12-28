import json, numpy as np
d=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/skeleton.json'))
o=d['outlines']['femur_left_outer_CLQ_scaled_to_USNM4734']
key=[k for k in o if isinstance(o[k],list) and len(o[k])>20][0]
P=np.array(o[key],float); print(key,P.shape,P.min(0),P.max(0))
# straight greatest length
from itertools import combinations
D=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); i,j=np.unravel_index(D.argmax(),D.shape)
print('greatest',D.max(),P[i],P[j])
def curve(side):
    # convex-hull like tape along the front edge from top to bottom
    top=P[:,1].argmax(); bot=P[:,1].argmin()
    n=len(P); a,b=sorted((top,bot))
    s1=P[a:b+1]; s2=np.vstack([P[b:],P[:a+1]])
    for s in (s1,s2):
        L=np.sqrt((np.diff(s,axis=0)**2).sum(1)).sum()
        print('edge length',L,'mean x',s[:,0].mean(), 'top',P[top],'bot',P[bot])
curve(0)
# tape measure: hull of the front side
from scipy.spatial import ConvexHull
h=ConvexHull(P); H=P[h.vertices]
top=H[:,1].argmax(); bot=H[:,1].argmin(); n=len(H)
def path(a,b,step):
    L=0;i=a;xs=[]
    while i!=b:
        k=(i+step)%n; L+=np.hypot(*(H[k]-H[i])); xs.append(H[i,0]); i=k
    return L,np.mean(xs)
print('hull paths',path(top,bot,1),path(top,bot,-1))
