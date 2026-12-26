"""Speed of the spike tips when the tail swings from side to side, computed from evidence.json alone (cosine swing, tips of the horn)."""
import sys; sys.path[:0]=['/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/check/pack']
import numpy as np, geo
E=geo.evidence(); A=geo.Animal(E); R=E['recommendation']
def tips(s,up=0):
    T=A.pose(**geo.limit_args(R,tail=(s,up)))
    o={}
    for q in R['spikes']['rows']:
        b=np.array(q['base'],float); u=np.array(q['direction'],float); u/=np.linalg.norm(u); p=np.array(q['tip_with_horn'],float); n=q['vertebra']; o[q['name']]=T[n][0]@p+T[n][1]
    return o
if __name__=='__main__':
    for S in (1.0,0.7):
        ts=np.linspace(0,1,401); P=[tips(S*np.cos(np.pi*t)) for t in ts]
        for k in P[0]:
            X=np.array([p[k] for p in P]); d=np.linalg.norm(np.diff(X,axis=0),axis=1); print('+-%.0f deg'%(139.5*S),k,'path %.2f m'%d.sum(),'largest speed at 1.0 s: %.1f m/s'%(d.max()*400))
