import sys,numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
f=sys.argv[1]; use=[int(i) for i in sys.argv[2].split(',')]; ref=[int(i) for i in sys.argv[3].split(',')] if len(sys.argv)>3 else []
z=np.load(f); T=z['T'][:,use]; fps=float(z['fps']); f0=int(z['f0']); n=len(T)
T=gaussian_filter1d(T,1.0,axis=0); R=T.mean(0); Rc=R-R.mean(0)
A=[]; res=[]
for q in T:
    d=q-q.mean(0); M,*_=np.linalg.lstsq(Rc,d,rcond=None); A.append(M.T); res.append(np.sqrt(((Rc@M-d)**2).sum(1).mean()))
A=np.array(A); area=np.sqrt(np.abs(np.linalg.det(A)))
S=np.array([np.linalg.svd(a)[1] for a in A])
t=(np.arange(n)+f0)/fps
tr=gaussian_filter1d(area,25,mode='nearest'); d=area/tr-1
pk,_=find_peaks(d,distance=14,prominence=0.008); vl,_=find_peaks(-d,distance=14,prominence=0.008)
print('fit error px',np.mean(res).round(2),' area^0.5 range',area.min().round(3),area.max().round(3))
print('inflated at s',t[pk].round(2),(100*d[pk]).round(1),'%'); print('contracted at s',t[vl].round(2),(100*d[vl]).round(1),'%')
ev=sorted([(i,1) for i in pk]+[(i,-1) for i in vl])
for (i,a),(j,b) in zip(ev,ev[1:]): 
    if a!=b: print('  ','contract' if a>0 else 'fill   ',f'{t[i]:.2f}->{t[j]:.2f} s ({t[j]-t[i]:.2f}) linear size {100*(area[j]/area[i]-1):+.1f} %  axes {100*(S[j]/S[i]-1).round(3)}')
if ref:
    H=gaussian_filter1d(z['T'][:,ref],1,axis=0).mean(1); print('head moves px: x',np.ptp(H[:,0]).round(1),'y',np.ptp(H[:,1]).round(1))
np.savez(f.replace('.npz','_strain.npz'),t=t,size=area,A=A)
