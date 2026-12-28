import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from pieces import *
from functools import lru_cache
def best(stations,mass,tol,label):
    st=list(stations); n=len(st)
    @lru_cache(None)
    def cost(i,j): return hull_out([ring(x) for x in st[i:j+1]])
    INF=(99,9)
    f=[(0,0,None)]+[None]*(n-1)
    for j in range(1,n):
        c=None
        for i in range(j):
            if f[i] is None: continue
            v,o=cost(i,j)
            if o[0]<=tol:
                k=(f[i][0]+1,max(f[i][1],o[0]),i)
                if c is None or k[:2]<c[:2]: c=k
        f[j]=c
    cuts=[]; j=n-1
    if f[j] is None: print(label,'no solution at',tol); return
    while j: cuts.append((f[j][2],j)); j=f[j][2]
    cuts=cuts[::-1]; V=sum(cost(i,j)[0] for i,j in cuts)
    print(f'{label} tol {tol*1000:.0f}: {len(cuts)} pieces, V {V:.4f}, {mass/V:.0f} kg/m3: '+', '.join(f'{st[i]:.3f}..{st[j]:.3f} ({cost(i,j)[1][0]*1000:.0f})' for i,j in cuts))
tr=[-.29,-.14,0,.14,.28,.4,.52,.64,.76,.88,1.0,1.12,1.24,1.33,1.42,1.497]
tb=[-1.787,-1.55,-1.25,-1.1,-.95,-.8,-.64,-.52,-.4,-.29]
td=[-4.929,-4.88,-4.8,-4.6,-4.3,-4.0,-3.65,-3.3,-2.95,-2.6,-2.25,-1.9,-1.787]
nk=[1.497,1.55,1.6,1.68,1.76,1.84,1.92,2.0,2.07,2.14,2.21]
for tol in (.006,.008,.010,.012,.015,.02):
    best(tr,508.6,tol,'trunk'); best(tb,259.6,tol,'tail base'); best(td,96.8,tol,'tail distal'); best(nk,85.4,tol,'neck')
