# orientation and spacing of fine parallel relief in a photo region: surf_ridges.py img x0 y0 x1 y1 px_per_mm [minmm maxmm]
import sys, numpy as np
from PIL import Image
from skimage import filters, transform
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); lo=float(sys.argv[7]) if len(sys.argv)>7 else 0.6; hi=float(sys.argv[8]) if len(sys.argv)>8 else 12
im=np.asarray(Image.open(f).convert('L')).astype(float)/255
r=im[y0:y1,x0:x1]; r=filters.gaussian(r,0.8)-filters.gaussian(r,hi*s/2); r/= (np.sqrt(filters.gaussian(r**2,hi*s))+1e-3)
gx=filters.sobel_v(r); gy=filters.sobel_h(r)
Jxx,Jyy,Jxy=(gx**2).mean(),(gy**2).mean(),(gx*gy).mean()
th=0.5*np.degrees(np.arctan2(2*Jxy,Jxx-Jyy)); coh=np.hypot(Jxx-Jyy,2*Jxy)/(Jxx+Jyy)
line=(th+90)%180
print('gradient dir %.0f, ridge line direction %.0f deg (image, y down, from +x), coherence %.2f'%(th,line,coh))
best=None
for a in np.arange(0,180,3):
    q=transform.rotate(r,a,resize=False,mode='reflect'); h,w=q.shape; c=q[h//6:5*h//6,w//6:5*w//6]
    p=c.mean(1); v=p.var()
    if best is None or v>best[0]: best=(v,a,p)
v,a,p=best; print('best projection: rotate by %d deg -> lines run at %d deg (y up from +x)'%(a,-a if a<90 else 180-a))
p=p-p.mean(); 
# local maxima spacing at scale lo..hi
from scipy.signal import find_peaks
for sm in (0.15,0.3,0.6):
    q=filters.gaussian(p,sm*s); 
    for sign,n in((1,'ridges'),(-1,'grooves')):
        k,_=find_peaks(sign*q,prominence=0.25*q.std()); d=np.diff(k)/s
        if len(d): print('smooth %.2f mm %s n=%d spacing mm median %.1f range %.1f-%.1f'%(sm,n,len(k),np.median(d),d.min(),d.max()))
