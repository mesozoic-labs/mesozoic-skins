"""Mean flattened arm width against the distance from the mouth; sucker pitch against the distance from the mouth; extrapolated sucker count."""
import json,numpy as np
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_fossils/holo/arm_table.json'
T=json.load(open(K)); arms=[k for k in T if k!='suckers']
q=np.arange(20,191,10)
M=np.full((len(arms),len(q)),np.nan)
for i,n in enumerate(arms):
    s,w=np.array(T[n]['stations']),np.array(T[n]['width'])
    for j,v in enumerate(q):
        if s[0]-5<=v<=s[-1]+3: M[i,j]=np.interp(v,s,w)
print('distance ',' '.join(f'{v:5d}' for v in q))
for i,n in enumerate(arms): print(f'{n:10s}',' '.join('  -- ' if np.isnan(x) else f'{x:5.1f}' for x in M[i]))
print('mean      ',' '.join('  -- ' if np.isnan(x) else f'{x:5.1f}' for x in np.nanmean(M,0)))
print('median    ',' '.join('  -- ' if np.isnan(x) else f'{x:5.1f}' for x in np.nanmedian(M,0)))
# suckers: straight distance from the mouth of each sucker and pitch to the next
P=[]
for k,v in T['suckers'].items():
    xy=np.array(v['xy']); r=np.hypot(*xy.T); o=np.argsort(r); xy=xy[o]; r=r[o]; p=np.hypot(*np.diff(xy,axis=0).T); m=(r[1:]+r[:-1])/2
    print(k,'n',len(r),'r',np.round(r[[0,-1]],1),'pitch',[(round(float(a)),round(float(b),2)) for a,b in zip(m[::3],p[::3])]); P+=list(zip(m,p,[k]*len(m)))
P=np.array([(a,b) for a,b,_ in P])
for a in range(35,115,10):
    k=(P[:,0]>=a)&(P[:,0]<a+10)
    if k.any(): print(a,a+10,'pitch median',round(float(np.median(P[k,1])),2),'n',k.sum(), 'range',P[k,1].min().round(2),P[k,1].max().round(2))
