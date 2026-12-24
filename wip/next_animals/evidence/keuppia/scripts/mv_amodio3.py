import numpy as np, json
from scipy.ndimage import gaussian_filter1d, median_filter
from scipy.signal import find_peaks
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/'
z=np.load(R+'amodio_spots.npz'); I=z['I']; T=z['T']; names=list(z['names']); t=I/30
k=[names.index(n) for n in ('lowL','lowR','top','midL','midR','gL','r1','r2','m1','m2','low3','low4')]
S=T[:,k]; ref=np.median(S-S.mean(1,keepdims=True),axis=0)
A=[];E=[]
for q in S:
    w=np.ones(len(q))
    for _ in range(6):
        c=(w[:,None]*q).sum(0)/w.sum(); r0=(w[:,None]*ref).sum(0)/w.sum(); M,*_=np.linalg.lstsq((ref-r0)*w[:,None]**.5,(q-c)*w[:,None]**.5,rcond=None)
        e=np.hypot(*((ref-r0)@M-(q-c)).T); w=1/(1+(e/1.0)**2)
    A.append(M.T); E.append(np.sqrt((w*e**2).sum()/w.sum()))
A=np.array(A); print('fit error px',np.mean(E).round(2))
# mantle axis direction in the picture: from gL to r2 (ref)
ax=ref[k.index(names.index('r2'))]-ref[k.index(names.index('gL'))]; ax/=np.hypot(*ax); ac=np.array([-ax[1],ax[0]])
L=np.array([np.hypot(*(a@ax)) for a in A]); Wd=np.array([abs((a@ax)[0]*(a@ac)[1]-(a@ax)[1]*(a@ac)[0])/np.hypot(*(a@ax)) for a in A])
sm=lambda v: gaussian_filter1d(median_filter(v,3),1.0)
L,Wd=sm(L),sm(Wd)
v=np.load(R+'amodio_track.npz'); vi=v['idx'][:-1]; vv=v['v']; sp=np.hypot(*np.array([gaussian_filter1d(np.nan_to_num(vv[:,j]),1.5) for j in (0,1)]))*30
P=v['P']; mk=np.hypot(P[:,5,0]-P[:,0,0],P[:,5,1]-P[:,0,1])[:-1]*1.15
spL=np.interp(t,(vi+.5)/30,sp/mk)
trend=gaussian_filter1d(Wd,14,mode='nearest'); trL=gaussian_filter1d(L,14,mode='nearest')
for i in range(0,len(t),2): print(f'{t[i]:.2f}s width {Wd[i]:.3f} ({100*(Wd[i]/trend[i]-1):+5.1f}%) length {L[i]:.3f} ({100*(L[i]/trL[i]-1):+5.1f}%) speed {spL[i]:.2f} DML/s')
np.savez(R+'amodio_cycle.npz',t=t,W=Wd,L=L,v=spL,Wd=Wd/trend,Ld=L/trL)
