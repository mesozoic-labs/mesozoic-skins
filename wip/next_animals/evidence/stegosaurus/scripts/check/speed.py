# speed of the spike tips for a sweep from one tail limit to the other in T seconds (cosine in time), corrected limits
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check')
import poses as P, numpy as np
w=lambda k:P.TL(k,False)
def tip(a,k=0): T=P.pose(tside=lambda q:a*w(q)); return np.array(P.ap(T,'CD35',(-2.599,.315,1.756))) , np.array(P.ap(T,'CD39',(-2.829,.226,1.73)))
for T in (.6,.8,1.0,1.5):
    t=np.linspace(0,T,161); X=np.array([tip(np.cos(np.pi*q/T)) for q in t]); V=np.linalg.norm(np.diff(X,axis=0),axis=2)/(t[1]-t[0]); print('T %.1f s: front spike tip max %.1f m/s, rear %.1f; path front %.2f m'%(T,V[:,0].max(),V[:,1].max(),np.linalg.norm(np.diff(X[:,0],axis=0),axis=1).sum()))
