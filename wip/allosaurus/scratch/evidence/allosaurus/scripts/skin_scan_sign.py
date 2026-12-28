import numpy as np
from scipy import ndimage as ndi
from skimage import feature
d=np.load('papers/morphomuseum162/scan/full.npz'); H=d['H'].astype(float); M=d['M']; px=float(d['px'])
def nsm(H,M,s):
    a=ndi.gaussian_filter(np.where(M,H,0.0),s); b=ndi.gaussian_filter(M.astype(float),s); return a/np.maximum(b,1e-6)
h,w=H.shape
def win(x0,x1,y0,y1): return slice(h-y1,h-y0), slice(x0,x1)
W=win(430,600,180,400)   # clean middle, 17 x 22 mm
for s in (1.5,2,2.5,3,4):
    B=nsm(H,M,s)-nsm(H,M,s*4)
    b=B[W]; L=ndi.laplace(nsm(H,M,s))[W]/px**2
    mx=feature.peak_local_max(b,min_distance=int(3),exclude_border=2); mn=feature.peak_local_max(-b,min_distance=int(3),exclude_border=2)
    A=b.size*px*px
    print('sigma mm',s*px,'std',b.std().round(4),'skew h',(((b-b.mean())**3).mean()/b.std()**3).round(2),'skew lap',(((L-L.mean())**3).mean()/L.std()**3).round(2),'maxima',len(mx),'minima',len(mn),'area/max',round(A/len(mx),2),'area/min',round(A/len(mn),2))
# dominant spacing from the power spectrum of the middle
B=nsm(H,M,1.0)-nsm(H,M,15); b=B[W]; b=b-b.mean(); ww=np.hanning(b.shape[0])[:,None]*np.hanning(b.shape[1])[None]
F=np.abs(np.fft.fft2(b*ww,(512,512)))**2; fy=np.fft.fftfreq(512,px)[:,None]; fx=np.fft.fftfreq(512,px)[None]; fr=np.hypot(fx,fy)
bins=np.arange(0.05,1.5,0.05); 
for a,bb in zip(bins[:-1],bins[1:]):
    m=(fr>=a)&(fr<bb); print(f'{1/((a+bb)/2):.2f} mm  power*f^2 {F[m].mean()*((a+bb)/2)**2:.3f}')
